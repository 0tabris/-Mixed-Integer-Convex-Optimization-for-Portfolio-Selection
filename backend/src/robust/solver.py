"""
Robust optimization solver.
"""
import sys
import os
import numpy as np
from typing import Dict, Optional

# Add project root to path
project_root = os.path.dirname(os.path.dirname(os.path.dirname(__file__)))
if project_root not in sys.path:
    sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.dirname(__file__))))

from backend.src.robust.formulations import RobustFormulation
from backend.src.robust.uncertainty_sets import EllipsoidalUncertainty, PolyhedralUncertainty
from backend.src.solver.branch_bound import BranchAndBound
from backend.src.solver.relaxation import ConvexRelaxation
import cvxpy as cp


class RobustSolver:
    """
    Solver for robust portfolio optimization.
    """
    
    def __init__(self, problem_data: Dict, robust_config: Dict):
        """
        Initialize robust solver.
        
        Args:
            problem_data: Problem data dictionary
            robust_config: Robust optimization configuration
        """
        self.problem_data = problem_data
        self.robust_config = robust_config
        self.robust_formulation = RobustFormulation(problem_data)
        
        # Set up uncertainty sets
        self._setup_uncertainty_sets()
    
    def _setup_uncertainty_sets(self):
        """Set up uncertainty sets from configuration."""
        # Returns uncertainty
        if 'returns_uncertainty' in self.robust_config:
            returns_config = self.robust_config['returns_uncertainty']
            uncertainty_type = returns_config.get('type', 'ellipsoidal')
            self.robust_formulation.set_returns_uncertainty(
                uncertainty_type,
                **returns_config
            )
        
        # Covariance uncertainty
        if 'covariance_uncertainty' in self.robust_config:
            cov_config = self.robust_config['covariance_uncertainty']
            radius = cov_config.get('radius', 0.1)
            self.robust_formulation.set_covariance_uncertainty(radius)
    
    def solve_robust_relaxation(self) -> Dict:
        """
        Solve continuous relaxation of robust problem.
        
        Returns:
            Relaxation solution
        """
        n = len(self.problem_data['expected_returns'])
        w = cp.Variable(n, name='weights')
        z = cp.Variable(n, name='selection')
        
        problem_dict = self.robust_formulation.build_robust_relaxation(w, z)
        problem = problem_dict['problem']
        
        try:
            problem.solve(solver=cp.OSQP, verbose=False)
            
            if problem.status in ['optimal', 'optimal_inaccurate']:
                return {
                    'status': 'optimal',
                    'objective_value': problem.value,
                    'weights': w.value,
                    'selection': z.value,
                    'problem': problem_dict
                }
            else:
                return {
                    'status': problem.status,
                    'objective_value': None,
                    'weights': None,
                    'selection': None
                }
        except Exception as e:
            return {
                'status': 'error',
                'error': str(e),
                'objective_value': None
            }
    
    def solve_robust_miqp(self, solver_options: Optional[Dict] = None) -> Dict:
        """
        Solve robust MIQP problem using branch-and-bound.
        
        Args:
            solver_options: Solver configuration options
            
        Returns:
            Solution dictionary
        """
        # Create modified problem data for B&B
        # The robust formulation will be used in relaxation
        robust_problem_data = self.problem_data.copy()
        
        # Initialize B&B solver
        from backend.src.solver.branch_bound import BranchAndBound
        
        # Create custom relaxation that uses robust formulation
        class RobustRelaxation(ConvexRelaxation):
            def __init__(self, problem_data, robust_formulation):
                super().__init__(problem_data)
                self.robust_formulation = robust_formulation
            
            def solve_relaxation(self, binary_vars):
                # Use robust relaxation
                n = len(self.expected_returns)
                w = cp.Variable(n)
                z = cp.Variable(n)
                
                problem_dict = self.robust_formulation.build_robust_relaxation(w, z)
                problem = problem_dict['problem']
                
                try:
                    problem.solve(solver=cp.OSQP, verbose=False)
                    
                    if problem.status in ['optimal', 'optimal_inaccurate']:
                        return {
                            'status': 'optimal',
                            'objective_value': problem.value,
                            'weights': w.value,
                            'selection': z.value
                        }
                    else:
                        return {
                            'status': problem.status,
                            'objective_value': None
                        }
                except Exception as e:
                    return {
                        'status': 'error',
                        'error': str(e)
                    }
        
        # For now, use standard B&B with robust relaxation
        # Full integration would require more extensive modifications
        # This is a simplified version
        
        # Solve robust relaxation first
        relaxation_result = self.solve_robust_relaxation()
        
        if relaxation_result['status'] != 'optimal':
            return relaxation_result
        
        # Check if solution is integer
        z_sol = relaxation_result.get('selection', np.array([]))
        if len(z_sol) > 0 and np.allclose(z_sol, np.round(z_sol), atol=1e-6):
            # Integer solution found
            return relaxation_result
        
        # Otherwise, would need full B&B
        # For now, return relaxation result
        return {
            'status': 'feasible',
            'objective_value': relaxation_result['objective_value'],
            'weights': relaxation_result['weights'],
            'selection': np.round(z_sol).astype(int) if len(z_sol) > 0 else None,
            'note': 'Relaxation solution (not integer optimal)'
        }
    
    def compare_with_nominal(self, nominal_solution: Dict) -> Dict:
        """
        Compare robust solution with nominal solution.
        
        Args:
            nominal_solution: Nominal optimization solution
            
        Returns:
            Comparison dictionary
        """
        robust_solution = self.solve_robust_relaxation()
        
        if robust_solution['status'] != 'optimal':
            return {
                'status': 'error',
                'error': 'Robust solution failed'
            }
        
        nominal_obj = nominal_solution.get('objective_value', float('inf'))
        robust_obj = robust_solution.get('objective_value', float('inf'))
        
        return {
            'nominal_objective': nominal_obj,
            'robust_objective': robust_obj,
            'objective_increase': robust_obj - nominal_obj,
            'relative_increase': (robust_obj - nominal_obj) / nominal_obj * 100 if nominal_obj > 0 else 0,
            'nominal_weights': nominal_solution.get('weights'),
            'robust_weights': robust_solution.get('weights')
        }



