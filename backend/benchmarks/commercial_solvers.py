"""
Commercial solver integration for benchmarking.
"""
import numpy as np
from typing import Dict, Optional, Any, List
import logging

logger = logging.getLogger(__name__)


class SolverInterface:
    """
    Base interface for solvers.
    """
    
    def solve(self, problem_data: Dict, solver_options: Optional[Dict] = None) -> Dict:
        """
        Solve portfolio optimization problem.
        
        Args:
            problem_data: Problem data dictionary
            solver_options: Solver-specific options
            
        Returns:
            Solution dictionary
        """
        raise NotImplementedError


class CPLEXInterface(SolverInterface):
    """
    CPLEX solver interface.
    """
    
    def __init__(self):
        """Initialize CPLEX interface."""
        try:
            import cplex
            self.cplex = cplex
            self.available = True
        except ImportError:
            self.available = False
            logger.warning("CPLEX not available")
    
    def solve(self, problem_data: Dict, solver_options: Optional[Dict] = None) -> Dict:
        """
        Solve using CPLEX.
        
        Args:
            problem_data: Problem data dictionary
            solver_options: CPLEX options
            
        Returns:
            Solution dictionary
        """
        if not self.available:
            return {'status': 'error', 'error': 'CPLEX not available'}
        
        try:
            import cplex
            
            n = problem_data['n_assets']
            expected_returns = np.array(problem_data['expected_returns'])
            covariance = np.array(problem_data.get('covariance'))
            constraints = problem_data.get('constraints', {})
            
            # Create CPLEX problem
            prob = cplex.Cplex()
            prob.set_results_stream(None)  # Suppress output
            
            # Variables: w (continuous) and z (binary)
            prob.variables.add(
                names=[f"w_{i}" for i in range(n)],
                lb=[0.0] * n,
                ub=[constraints.get('max_weight', 1.0)] * n
            )
            
            prob.variables.add(
                names=[f"z_{i}" for i in range(n)],
                types=[prob.variables.type.binary] * n
            )
            
            # Objective: minimize w^T Σ w
            if covariance is not None:
                # Quadratic objective
                qmat = []
                for i in range(n):
                    for j in range(i, n):
                        if i == j:
                            qmat.append([i, j, covariance[i, i]])
                        else:
                            qmat.append([i, j, 2 * covariance[i, j]])
                
                prob.objective.set_quadratic(qmat)
                prob.objective.set_sense(prob.objective.sense.minimize)
            else:
                # Linear objective (placeholder)
                prob.objective.set_linear([(i, 0.0) for i in range(n)])
                prob.objective.set_sense(prob.objective.sense.minimize)
            
            # Constraints
            # Budget: sum(w) = 1
            prob.linear_constraints.add(
                lin_expr=[[list(range(n)), [1.0] * n]],
                senses=["E"],
                rhs=[1.0]
            )
            
            # Linking: w <= M * z
            M = constraints.get('big_m', 1.0)
            for i in range(n):
                prob.linear_constraints.add(
                    lin_expr=[[[i, n + i], [1.0, -M]]],
                    senses=["L"],
                    rhs=[0.0]
                )
            
            # Cardinality: sum(z) <= K
            K = constraints.get('cardinality', n)
            prob.linear_constraints.add(
                lin_expr=[[list(range(n, 2 * n)), [1.0] * n]],
                senses=["L"],
                rhs=[K]
            )
            
            # Set solver options
            if solver_options:
                if 'time_limit' in solver_options:
                    prob.parameters.timelimit.set(solver_options['time_limit'])
                if 'mip_gap' in solver_options:
                    prob.parameters.mip.tolerances.mipgap.set(solver_options['mip_gap'])
            
            # Solve
            prob.solve()
            
            # Extract solution
            status = prob.solution.get_status()
            status_string = prob.solution.get_status_string()
            
            if status in [101, 102]:  # Optimal, optimal tolerance
                solution = prob.solution.get_values()
                weights = np.array(solution[:n])
                selection = np.array(solution[n:2*n])
                objective = prob.solution.get_objective_value()
                
                return {
                    'status': 'optimal',
                    'objective_value': objective,
                    'weights': weights.tolist(),
                    'selection': selection.tolist(),
                    'solver': 'CPLEX',
                    'solver_status': status_string
                }
            else:
                return {
                    'status': 'failed',
                    'solver': 'CPLEX',
                    'solver_status': status_string
                }
                
        except Exception as e:
            logger.error(f"CPLEX error: {str(e)}", exc_info=True)
            return {
                'status': 'error',
                'error': str(e),
                'solver': 'CPLEX'
            }


class GurobiInterface(SolverInterface):
    """
    Gurobi solver interface.
    """
    
    def __init__(self):
        """Initialize Gurobi interface."""
        try:
            import gurobipy as gp
            self.gp = gp
            self.available = True
        except ImportError:
            self.available = False
            logger.warning("Gurobi not available")
    
    def solve(self, problem_data: Dict, solver_options: Optional[Dict] = None) -> Dict:
        """
        Solve using Gurobi.
        
        Args:
            problem_data: Problem data dictionary
            solver_options: Gurobi options
            
        Returns:
            Solution dictionary
        """
        if not self.available:
            return {'status': 'error', 'error': 'Gurobi not available'}
        
        try:
            import gurobipy as gp
            
            n = problem_data['n_assets']
            expected_returns = np.array(problem_data['expected_returns'])
            covariance = np.array(problem_data.get('covariance'))
            constraints = problem_data.get('constraints', {})
            
            # Create model
            model = gp.Model("Portfolio")
            model.setParam('OutputFlag', 0)  # Suppress output
            
            # Variables
            w = model.addVars(n, lb=0.0, ub=constraints.get('max_weight', 1.0), name="w")
            z = model.addVars(n, vtype=gp.GRB.BINARY, name="z")
            
            # Objective: minimize w^T Σ w
            if covariance is not None:
                obj = gp.quicksum(covariance[i, j] * w[i] * w[j] 
                                 for i in range(n) for j in range(n))
                model.setObjective(obj, gp.GRB.MINIMIZE)
            else:
                model.setObjective(0.0, gp.GRB.MINIMIZE)
            
            # Constraints
            # Budget
            model.addConstr(gp.quicksum(w[i] for i in range(n)) == 1.0, "budget")
            
            # Linking
            M = constraints.get('big_m', 1.0)
            for i in range(n):
                model.addConstr(w[i] <= M * z[i], f"link_{i}")
            
            # Cardinality
            K = constraints.get('cardinality', n)
            model.addConstr(gp.quicksum(z[i] for i in range(n)) <= K, "cardinality")
            
            # Set options
            if solver_options:
                if 'time_limit' in solver_options:
                    model.setParam('TimeLimit', solver_options['time_limit'])
                if 'mip_gap' in solver_options:
                    model.setParam('MIPGap', solver_options['mip_gap'])
            
            # Solve
            model.optimize()
            
            # Extract solution
            if model.status == gp.GRB.OPTIMAL:
                weights = np.array([w[i].x for i in range(n)])
                selection = np.array([z[i].x for i in range(n)])
                objective = model.objVal
                
                return {
                    'status': 'optimal',
                    'objective_value': objective,
                    'weights': weights.tolist(),
                    'selection': selection.tolist(),
                    'solver': 'Gurobi',
                    'solver_status': model.status
                }
            else:
                return {
                    'status': 'failed',
                    'solver': 'Gurobi',
                    'solver_status': model.status
                }
                
        except Exception as e:
            logger.error(f"Gurobi error: {str(e)}", exc_info=True)
            return {
                'status': 'error',
                'error': str(e),
                'solver': 'Gurobi'
            }


class MOSEKInterface(SolverInterface):
    """
    MOSEK solver interface.
    """
    
    def __init__(self):
        """Initialize MOSEK interface."""
        try:
            import mosek
            self.mosek = mosek
            self.available = True
        except ImportError:
            self.available = False
            logger.warning("MOSEK not available")
    
    def solve(self, problem_data: Dict, solver_options: Optional[Dict] = None) -> Dict:
        """
        Solve using MOSEK.
        
        Args:
            problem_data: Problem data dictionary
            solver_options: MOSEK options
            
        Returns:
            Solution dictionary
        """
        if not self.available:
            return {'status': 'error', 'error': 'MOSEK not available'}
        
        # MOSEK integration would go here
        # For now, return not implemented
        return {
            'status': 'error',
            'error': 'MOSEK interface not fully implemented',
            'solver': 'MOSEK'
        }


class UnifiedSolverInterface:
    """
    Unified interface for multiple solvers.
    """
    
    def __init__(self):
        """Initialize unified interface."""
        self.solvers = {
            'cplex': CPLEXInterface(),
            'gurobi': GurobiInterface(),
            'mosek': MOSEKInterface()
        }
    
    def get_available_solvers(self) -> List[str]:
        """
        Get list of available solvers.
        
        Returns:
            List of solver names
        """
        available = []
        for name, solver in self.solvers.items():
            if hasattr(solver, 'available') and solver.available:
                available.append(name)
        return available
    
    def solve(self, solver_name: str, problem_data: Dict,
              solver_options: Optional[Dict] = None) -> Dict:
        """
        Solve using specified solver.
        
        Args:
            solver_name: Name of solver ('cplex', 'gurobi', 'mosek')
            problem_data: Problem data dictionary
            solver_options: Solver-specific options
            
        Returns:
            Solution dictionary
        """
        if solver_name not in self.solvers:
            return {
                'status': 'error',
                'error': f'Unknown solver: {solver_name}'
            }
        
        solver = self.solvers[solver_name]
        return solver.solve(problem_data, solver_options)

