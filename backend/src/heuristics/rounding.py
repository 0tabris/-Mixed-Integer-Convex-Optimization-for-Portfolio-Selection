"""
Rounding heuristics for portfolio optimization.
"""
import numpy as np
from typing import Dict, List, Optional, Tuple
import cvxpy as cp
from backend.src.solver.relaxation import ConvexRelaxation


class RoundingHeuristic:
    """
    Rounding heuristics to convert fractional solutions to integer solutions.
    """
    
    def __init__(self, problem_data: Dict):
        """
        Initialize rounding heuristic.
        
        Args:
            problem_data: Problem data dictionary
        """
        self.problem_data = problem_data
        self.relaxation = ConvexRelaxation(problem_data)
        self.constraints = problem_data.get('constraints', {})
    
    def simple_rounding(self, relaxation_result: Optional[Dict] = None) -> Dict:
        """
        Simple rounding: round fractional binary variables to nearest integer.
        
        Args:
            relaxation_result: Optional pre-computed relaxation result
            
        Returns:
            Rounded solution dictionary
        """
        # Solve continuous relaxation if not provided
        if relaxation_result is None:
            relaxation_result = self.relaxation.solve_relaxation([])
        
        if relaxation_result['status'] != 'optimal':
            return {
                'status': 'failed',
                'error': 'Relaxation not optimal',
                'solution': None
            }
        
        z_sol = relaxation_result.get('selection', np.array([]))
        w_sol = relaxation_result.get('weights', np.array([]))
        
        if len(z_sol) == 0 or len(w_sol) == 0:
            return {
                'status': 'failed',
                'error': 'No solution found',
                'solution': None
            }
        
        # Round binary variables
        z_rounded = np.round(z_sol).astype(int)
        
        # Fix rounded variables and re-optimize continuous variables
        fixed_vars = {i: int(z_rounded[i]) for i in range(len(z_rounded))}
        
        # Re-optimize with fixed binary variables
        result = self._fix_and_optimize(fixed_vars, w_sol)
        
        return result
    
    def iterative_rounding(self, max_iterations: int = 10) -> Dict:
        """
        Iterative rounding: round most confident variables first.
        
        Args:
            max_iterations: Maximum number of rounding iterations
            
        Returns:
            Rounded solution dictionary
        """
        # Solve initial relaxation
        relaxation_result = self.relaxation.solve_relaxation([])
        
        if relaxation_result['status'] != 'optimal':
            return {
                'status': 'failed',
                'error': 'Initial relaxation not optimal',
                'solution': None
            }
        
        z_sol = relaxation_result.get('selection', np.array([]))
        w_sol = relaxation_result.get('weights', np.array([]))
        
        if len(z_sol) == 0:
            return {
                'status': 'failed',
                'error': 'No solution found',
                'solution': None
            }
        
        fixed_vars = {}
        n = len(z_sol)
        
        for iteration in range(max_iterations):
            # Find most confident fractional variable
            fractional = np.where((z_sol > 1e-6) & (z_sol < 1 - 1e-6))[0]
            
            if len(fractional) == 0:
                # All variables are integer
                break
            
            # Round most confident (closest to 0 or 1)
            distances = np.minimum(z_sol[fractional], 1 - z_sol[fractional])
            most_confident_idx = fractional[np.argmin(distances)]
            
            # Round to nearest integer
            fixed_vars[most_confident_idx] = int(np.round(z_sol[most_confident_idx]))
            
            # Re-solve with fixed variables
            new_result = self._fix_and_optimize(fixed_vars, w_sol)
            
            if new_result['status'] == 'optimal':
                z_sol = new_result.get('selection', z_sol)
                w_sol = new_result.get('weights', w_sol)
            else:
                # If fixing causes infeasibility, try opposite rounding
                fixed_vars[most_confident_idx] = 1 - fixed_vars[most_confident_idx]
                new_result = self._fix_and_optimize(fixed_vars, w_sol)
                
                if new_result['status'] == 'optimal':
                    z_sol = new_result.get('selection', z_sol)
                    w_sol = new_result.get('weights', w_sol)
                else:
                    # Remove this variable from consideration
                    fixed_vars.pop(most_confident_idx, None)
        
        # Final rounding of remaining fractional variables
        for i in range(n):
            if i not in fixed_vars:
                fixed_vars[i] = int(np.round(z_sol[i]))
        
        # Final optimization
        result = self._fix_and_optimize(fixed_vars, w_sol)
        
        return result
    
    def _fix_and_optimize(self, fixed_vars: Dict[int, int], 
                         initial_weights: Optional[np.ndarray] = None) -> Dict:
        """
        Fix binary variables and optimize continuous variables.
        
        Args:
            fixed_vars: Dictionary of fixed variables {index: value}
            initial_weights: Optional initial weights for warm start
            
        Returns:
            Optimization result
        """
        n = len(self.problem_data['expected_returns'])
        covariance = self.problem_data.get('covariance')
        expected_returns = self.problem_data['expected_returns']
        constraints = self.constraints
        
        # Decision variables: only weights (selection is fixed)
        w = cp.Variable(n, name='weights')
        
        # Objective: minimize risk
        if isinstance(covariance, dict) and 'factor' in covariance:
            F = covariance['factor']
            D = covariance['diagonal']
            risk = cp.sum_squares(F.T @ w) + cp.quad_form(w, cp.diag(D))
        else:
            risk = cp.quad_form(w, covariance)
        
        objective = cp.Minimize(risk)
        
        # Constraints
        constraint_list = []
        
        # Fixed variable constraints: w_i = 0 if z_i = 0
        for i, z_val in fixed_vars.items():
            if z_val == 0:
                constraint_list.append(w[i] == 0)
        
        # Budget constraint
        constraint_list.append(cp.sum(w) == 1.0)
        
        # Long-only constraint
        if constraints.get('long_only', True):
            constraint_list.append(w >= 0)
        
        # Cardinality constraint
        K = constraints.get('cardinality', n)
        num_selected = sum(fixed_vars.values())
        if num_selected > K:
            # Too many selected, need to repair
            return {
                'status': 'infeasible',
                'error': f'Cardinality violation: {num_selected} > {K}',
                'solution': None
            }
        
        # Return constraint
        if 'return_target' in constraints:
            constraint_list.append(expected_returns @ w >= constraints['return_target'])
        
        # Sector constraints
        if 'sector_caps' in constraints:
            for sector, cap in constraints['sector_caps'].items():
                sector_indices = constraints.get('sector_mapping', {}).get(sector, [])
                if sector_indices:
                    constraint_list.append(cp.sum(w[sector_indices]) <= cap)
        
        # Concentration limits
        if 'max_weight' in constraints:
            constraint_list.append(w <= constraints['max_weight'])
        
        # Solve
        problem = cp.Problem(objective, constraint_list)
        
        try:
            problem.solve(solver=cp.OSQP, verbose=False)
            
            if problem.status in ['optimal', 'optimal_inaccurate']:
                w_sol = w.value
                z_sol = np.array([fixed_vars.get(i, 0) for i in range(n)])
                
                # Compute objective value
                if isinstance(covariance, dict) and 'factor' in covariance:
                    F = covariance['factor']
                    D = covariance['diagonal']
                    obj_value = np.sum((F.T @ w_sol)**2) + w_sol.T @ np.diag(D) @ w_sol
                else:
                    obj_value = w_sol.T @ covariance @ w_sol
                
                return {
                    'status': 'optimal',
                    'objective_value': obj_value,
                    'weights': w_sol,
                    'selection': z_sol,
                    'fixed_vars': fixed_vars
                }
            else:
                return {
                    'status': problem.status,
                    'error': f'Solver status: {problem.status}',
                    'solution': None
                }
        except Exception as e:
            return {
                'status': 'error',
                'error': str(e),
                'solution': None
            }
    
    def round_with_cardinality_repair(self, relaxation_result: Dict) -> Dict:
        """
        Round with cardinality constraint repair.
        
        Args:
            relaxation_result: Relaxation solution
            
        Returns:
            Rounded solution with cardinality repair
        """
        z_sol = relaxation_result.get('selection', np.array([]))
        w_sol = relaxation_result.get('weights', np.array([]))
        
        if len(z_sol) == 0:
            return {
                'status': 'failed',
                'error': 'No solution found',
                'solution': None
            }
        
        K = self.constraints.get('cardinality', len(z_sol))
        
        # Round all variables
        z_rounded = np.round(z_sol).astype(int)
        num_selected = np.sum(z_rounded)
        
        # Repair cardinality if needed
        if num_selected > K:
            # Remove assets with smallest weights
            selected_indices = np.where(z_rounded == 1)[0]
            weights_selected = w_sol[selected_indices]
            sort_idx = np.argsort(weights_selected)
            
            # Remove smallest K - num_selected assets
            num_to_remove = num_selected - K
            to_remove = selected_indices[sort_idx[:num_to_remove]]
            z_rounded[to_remove] = 0
        
        elif num_selected < K:
            # Add assets with largest weights
            unselected_indices = np.where(z_rounded == 0)[0]
            if len(unselected_indices) > 0:
                weights_unselected = w_sol[unselected_indices]
                sort_idx = np.argsort(-weights_unselected)  # Descending
                
                # Add largest K - num_selected assets
                num_to_add = min(K - num_selected, len(unselected_indices))
                to_add = unselected_indices[sort_idx[:num_to_add]]
                z_rounded[to_add] = 1
        
        # Fix and optimize
        fixed_vars = {i: int(z_rounded[i]) for i in range(len(z_rounded))}
        result = self._fix_and_optimize(fixed_vars, w_sol)
        
        return result



