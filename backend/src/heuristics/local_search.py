"""
Local search heuristics for portfolio optimization.
"""
import numpy as np
from typing import Dict, List, Optional, Tuple
import cvxpy as cp


class LocalSearch:
    """
    Local search heuristics: swap assets, 2-opt, 3-opt.
    """
    
    def __init__(self, problem_data: Dict):
        """
        Initialize local search.
        
        Args:
            problem_data: Problem data dictionary
        """
        self.problem_data = problem_data
        self.covariance = problem_data.get('covariance')
        self.expected_returns = problem_data['expected_returns']
        self.constraints = problem_data.get('constraints', {})
        self.n = len(self.expected_returns)
    
    def evaluate_solution(self, weights: np.ndarray, selection: np.ndarray) -> float:
        """
        Evaluate solution objective value.
        
        Args:
            weights: Portfolio weights
            selection: Binary selection vector
            
        Returns:
            Objective value (risk)
        """
        if isinstance(self.covariance, dict) and 'factor' in self.covariance:
            F = self.covariance['factor']
            D = self.covariance['diagonal']
            risk = np.sum((F.T @ weights)**2) + weights.T @ np.diag(D) @ weights
        else:
            risk = weights.T @ self.covariance @ weights
        
        return risk
    
    def swap_heuristic(self, initial_weights: np.ndarray, 
                     initial_selection: np.ndarray,
                     max_iterations: int = 100) -> Dict:
        """
        Swap heuristic: try swapping assets in/out of portfolio.
        
        Args:
            initial_weights: Initial portfolio weights
            initial_selection: Initial asset selection
            max_iterations: Maximum swap iterations
            
        Returns:
            Improved solution
        """
        current_weights = initial_weights.copy()
        current_selection = initial_selection.copy()
        current_obj = self.evaluate_solution(current_weights, current_selection)
        
        K = self.constraints.get('cardinality', self.n)
        improved = True
        iterations = 0
        
        while improved and iterations < max_iterations:
            improved = False
            iterations += 1
            
            # Get current selected and unselected assets
            selected = np.where(current_selection == 1)[0]
            unselected = np.where(current_selection == 0)[0]
            
            best_swap = None
            best_obj = current_obj
            
            # Try swapping each selected asset with each unselected asset
            for s_idx in selected:
                for u_idx in unselected:
                    # Create new selection
                    new_selection = current_selection.copy()
                    new_selection[s_idx] = 0
                    new_selection[u_idx] = 1
                    
                    # Optimize weights with new selection
                    new_result = self._optimize_weights(new_selection, current_weights)
                    
                    if new_result['status'] == 'optimal':
                        new_obj = new_result['objective_value']
                        
                        if new_obj < best_obj:
                            best_obj = new_obj
                            best_swap = (s_idx, u_idx, new_result['weights'], new_selection)
            
            # Apply best swap if found
            if best_swap is not None:
                s_idx, u_idx, new_weights, new_selection = best_swap
                current_weights = new_weights
                current_selection = new_selection
                current_obj = best_obj
                improved = True
        
        return {
            'status': 'optimal',
            'objective_value': current_obj,
            'weights': current_weights,
            'selection': current_selection,
            'iterations': iterations
        }
    
    def two_opt(self, initial_weights: np.ndarray,
               initial_selection: np.ndarray,
               max_iterations: int = 50) -> Dict:
        """
        2-Opt: Swap pairs of assets.
        
        Args:
            initial_weights: Initial portfolio weights
            initial_selection: Initial asset selection
            max_iterations: Maximum iterations
            
        Returns:
            Improved solution
        """
        current_weights = initial_weights.copy()
        current_selection = initial_selection.copy()
        current_obj = self.evaluate_solution(current_weights, current_selection)
        
        improved = True
        iterations = 0
        
        while improved and iterations < max_iterations:
            improved = False
            iterations += 1
            
            selected = np.where(current_selection == 1)[0]
            unselected = np.where(current_selection == 0)[0]
            
            best_swap = None
            best_obj = current_obj
            
            # Try swapping pairs: (selected1, selected2) with (unselected1, unselected2)
            for i, s1 in enumerate(selected):
                for j, s2 in enumerate(selected[i+1:], i+1):
                    for k, u1 in enumerate(unselected):
                        for u2 in unselected[k+1:]:
                            # Create new selection
                            new_selection = current_selection.copy()
                            new_selection[s1] = 0
                            new_selection[s2] = 0
                            new_selection[u1] = 1
                            new_selection[u2] = 1
                            
                            # Optimize weights
                            new_result = self._optimize_weights(new_selection, current_weights)
                            
                            if new_result['status'] == 'optimal':
                                new_obj = new_result['objective_value']
                                
                                if new_obj < best_obj:
                                    best_obj = new_obj
                                    best_swap = (new_result['weights'], new_selection)
            
            # Apply best swap
            if best_swap is not None:
                new_weights, new_selection = best_swap
                current_weights = new_weights
                current_selection = new_selection
                current_obj = best_obj
                improved = True
        
        return {
            'status': 'optimal',
            'objective_value': current_obj,
            'weights': current_weights,
            'selection': current_selection,
            'iterations': iterations
        }
    
    def three_opt(self, initial_weights: np.ndarray,
                 initial_selection: np.ndarray,
                 max_iterations: int = 20) -> Dict:
        """
        3-Opt: Swap triples of assets.
        
        Args:
            initial_weights: Initial portfolio weights
            initial_selection: Initial asset selection
            max_iterations: Maximum iterations
            
        Returns:
            Improved solution
        """
        current_weights = initial_weights.copy()
        current_selection = initial_selection.copy()
        current_obj = self.evaluate_solution(current_weights, current_selection)
        
        improved = True
        iterations = 0
        
        while improved and iterations < max_iterations:
            improved = False
            iterations += 1
            
            selected = np.where(current_selection == 1)[0]
            unselected = np.where(current_selection == 0)[0]
            
            if len(selected) < 3 or len(unselected) < 3:
                break
            
            best_swap = None
            best_obj = current_obj
            
            # Try swapping triples
            for s1, s2, s3 in [(selected[i], selected[j], selected[k])
                              for i in range(len(selected))
                              for j in range(i+1, len(selected))
                              for k in range(j+1, min(j+4, len(selected)))]:
                for u1, u2, u3 in [(unselected[i], unselected[j], unselected[k])
                                  for i in range(min(3, len(unselected)))
                                  for j in range(i+1, min(i+4, len(unselected)))
                                  for k in range(j+1, min(j+4, len(unselected)))]:
                    
                    # Create new selection
                    new_selection = current_selection.copy()
                    new_selection[s1] = 0
                    new_selection[s2] = 0
                    new_selection[s3] = 0
                    new_selection[u1] = 1
                    new_selection[u2] = 1
                    new_selection[u3] = 1
                    
                    # Optimize weights
                    new_result = self._optimize_weights(new_selection, current_weights)
                    
                    if new_result['status'] == 'optimal':
                        new_obj = new_result['objective_value']
                        
                        if new_obj < best_obj:
                            best_obj = new_obj
                            best_swap = (new_result['weights'], new_selection)
            
            # Apply best swap
            if best_swap is not None:
                new_weights, new_selection = best_swap
                current_weights = new_weights
                current_selection = new_selection
                current_obj = best_obj
                improved = True
        
        return {
            'status': 'optimal',
            'objective_value': current_obj,
            'weights': current_weights,
            'selection': current_selection,
            'iterations': iterations
        }
    
    def _optimize_weights(self, selection: np.ndarray,
                        initial_weights: Optional[np.ndarray] = None) -> Dict:
        """
        Optimize weights given fixed selection.
        
        Args:
            selection: Binary selection vector
            initial_weights: Optional initial weights
            
        Returns:
            Optimization result
        """
        n = self.n
        w = cp.Variable(n, name='weights')
        
        # Objective
        if isinstance(self.covariance, dict) and 'factor' in self.covariance:
            F = self.covariance['factor']
            D = self.covariance['diagonal']
            risk = cp.sum_squares(F.T @ w) + cp.quad_form(w, cp.diag(D))
        else:
            risk = cp.quad_form(w, self.covariance)
        
        objective = cp.Minimize(risk)
        
        # Constraints
        constraints = []
        
        # Selection constraints: w_i = 0 if selection[i] = 0
        for i in range(n):
            if selection[i] == 0:
                constraints.append(w[i] == 0)
        
        # Budget constraint
        constraints.append(cp.sum(w) == 1.0)
        
        # Long-only
        if self.constraints.get('long_only', True):
            constraints.append(w >= 0)
        
        # Return constraint
        if 'return_target' in self.constraints:
            constraints.append(self.expected_returns @ w >= self.constraints['return_target'])
        
        # Sector constraints
        if 'sector_caps' in self.constraints:
            for sector, cap in self.constraints['sector_caps'].items():
                sector_indices = self.constraints.get('sector_mapping', {}).get(sector, [])
                if sector_indices:
                    constraints.append(cp.sum(w[sector_indices]) <= cap)
        
        # Concentration limits
        if 'max_weight' in self.constraints:
            constraints.append(w <= self.constraints['max_weight'])
        
        # Solve
        problem = cp.Problem(objective, constraints)
        
        try:
            problem.solve(solver=cp.OSQP, verbose=False)
            
            if problem.status in ['optimal', 'optimal_inaccurate']:
                w_sol = w.value
                
                # Compute objective
                if isinstance(self.covariance, dict) and 'factor' in self.covariance:
                    F = self.covariance['factor']
                    D = self.covariance['diagonal']
                    obj_value = np.sum((F.T @ w_sol)**2) + w_sol.T @ np.diag(D) @ w_sol
                else:
                    obj_value = w_sol.T @ self.covariance @ w_sol
                
                return {
                    'status': 'optimal',
                    'objective_value': obj_value,
                    'weights': w_sol
                }
            else:
                return {
                    'status': problem.status,
                    'objective_value': None,
                    'weights': None
                }
        except Exception as e:
            return {
                'status': 'error',
                'error': str(e),
                'objective_value': None,
                'weights': None
            }



