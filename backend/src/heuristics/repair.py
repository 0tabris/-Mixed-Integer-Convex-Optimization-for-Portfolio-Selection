"""
Feasibility restoration and repair heuristics.
"""
import numpy as np
from typing import Dict, List, Optional, Tuple
import cvxpy as cp


class FeasibilityRepair:
    """
    Repair infeasible solutions to make them feasible.
    """
    
    def __init__(self, problem_data: Dict):
        """
        Initialize feasibility repair.
        
        Args:
            problem_data: Problem data dictionary
        """
        self.problem_data = problem_data
        self.covariance = problem_data.get('covariance')
        self.expected_returns = problem_data['expected_returns']
        self.constraints = problem_data.get('constraints', {})
        self.n = len(self.expected_returns)
    
    def detect_violations(self, weights: np.ndarray, 
                         selection: np.ndarray) -> Dict:
        """
        Detect constraint violations.
        
        Args:
            weights: Portfolio weights
            selection: Binary selection vector
            
        Returns:
            Dictionary of violations
        """
        violations = {
            'cardinality': False,
            'budget': False,
            'return': False,
            'sector': False,
            'concentration': False,
            'selection_consistency': False
        }
        
        # Cardinality violation
        K = self.constraints.get('cardinality', self.n)
        num_selected = np.sum(selection)
        if num_selected > K:
            violations['cardinality'] = True
            violations['cardinality_value'] = num_selected - K
        
        # Budget violation
        total_weight = np.sum(weights)
        if abs(total_weight - 1.0) > 1e-6:
            violations['budget'] = True
            violations['budget_value'] = total_weight - 1.0
        
        # Return constraint violation
        if 'return_target' in self.constraints:
            portfolio_return = np.sum(self.expected_returns * weights)
            if portfolio_return < self.constraints['return_target'] - 1e-6:
                violations['return'] = True
                violations['return_value'] = portfolio_return - self.constraints['return_target']
        
        # Sector constraint violations
        if 'sector_caps' in self.constraints and 'sector_mapping' in self.constraints:
            sector_violations = {}
            for sector, cap in self.constraints['sector_caps'].items():
                sector_indices = self.constraints['sector_mapping'].get(sector, [])
                if sector_indices:
                    sector_weight = np.sum(weights[sector_indices])
                    if sector_weight > cap + 1e-6:
                        sector_violations[sector] = sector_weight - cap
                        violations['sector'] = True
            violations['sector_details'] = sector_violations
        
        # Concentration violation
        if 'max_weight' in self.constraints:
            max_w = np.max(weights)
            if max_w > self.constraints['max_weight'] + 1e-6:
                violations['concentration'] = True
                violations['concentration_value'] = max_w - self.constraints['max_weight']
        
        # Selection consistency: weights should be 0 if selection is 0
        inconsistent = np.any((selection == 0) & (np.abs(weights) > 1e-6))
        if inconsistent:
            violations['selection_consistency'] = True
        
        return violations
    
    def repair_solution(self, weights: np.ndarray, 
                       selection: np.ndarray) -> Dict:
        """
        Repair infeasible solution.
        
        Args:
            weights: Portfolio weights (may be infeasible)
            selection: Binary selection vector (may be infeasible)
            
        Returns:
            Repaired solution
        """
        # Detect violations
        violations = self.detect_violations(weights, selection)
        
        # Repair selection consistency first
        if violations['selection_consistency']:
            selection = self._repair_selection_consistency(weights, selection)
        
        # Repair cardinality
        if violations['cardinality']:
            selection = self._repair_cardinality(selection, weights)
        
        # Re-optimize weights with repaired selection
        result = self._optimize_weights(selection)
        
        if result['status'] != 'optimal':
            # If optimization fails, try more aggressive repair
            selection = self._aggressive_repair(selection, weights)
            result = self._optimize_weights(selection)
        
        # Check if still infeasible
        if result['status'] == 'optimal':
            final_violations = self.detect_violations(
                result['weights'], selection
            )
            
            if any([final_violations[k] for k in final_violations 
                   if k not in ['cardinality_value', 'budget_value', 
                               'return_value', 'concentration_value', 
                               'sector_details']]):
                # Still has violations, return what we have
                return {
                    'status': 'partially_feasible',
                    'objective_value': result['objective_value'],
                    'weights': result['weights'],
                    'selection': selection,
                    'violations': final_violations
                }
            else:
                return {
                    'status': 'optimal',
                    'objective_value': result['objective_value'],
                    'weights': result['weights'],
                    'selection': selection
                }
        else:
            return {
                'status': result['status'],
                'error': 'Repair failed',
                'weights': None,
                'selection': None
            }
    
    def _repair_selection_consistency(self, weights: np.ndarray,
                                     selection: np.ndarray) -> np.ndarray:
        """Repair selection consistency."""
        new_selection = selection.copy()
        
        # If weight is non-zero, selection must be 1
        new_selection[np.abs(weights) > 1e-6] = 1
        
        # If selection is 0, weight must be 0 (handled in optimization)
        return new_selection
    
    def _repair_cardinality(self, selection: np.ndarray,
                           weights: np.ndarray) -> np.ndarray:
        """Repair cardinality violation."""
        K = self.constraints.get('cardinality', self.n)
        num_selected = np.sum(selection)
        
        if num_selected > K:
            # Remove assets with smallest weights
            selected_indices = np.where(selection == 1)[0]
            weights_selected = weights[selected_indices]
            sort_idx = np.argsort(weights_selected)
            
            # Remove smallest num_selected - K assets
            num_to_remove = num_selected - K
            to_remove = selected_indices[sort_idx[:num_to_remove]]
            
            new_selection = selection.copy()
            new_selection[to_remove] = 0
            
            return new_selection
        
        elif num_selected < K:
            # Add assets with largest weights (if they're currently 0)
            unselected_indices = np.where(selection == 0)[0]
            if len(unselected_indices) > 0:
                weights_unselected = weights[unselected_indices]
                sort_idx = np.argsort(-weights_unselected)  # Descending
                
                # Add largest K - num_selected assets
                num_to_add = min(K - num_selected, len(unselected_indices))
                to_add = unselected_indices[sort_idx[:num_to_add]]
                
                new_selection = selection.copy()
                new_selection[to_add] = 1
                
                return new_selection
        
        return selection
    
    def _aggressive_repair(self, selection: np.ndarray,
                          weights: np.ndarray) -> np.ndarray:
        """More aggressive repair strategy."""
        # Start with cardinality repair
        selection = self._repair_cardinality(selection, weights)
        
        # Ensure selection consistency
        selection = self._repair_selection_consistency(weights, selection)
        
        return selection
    
    def _optimize_weights(self, selection: np.ndarray) -> Dict:
        """Optimize weights given fixed selection."""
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
        
        # Selection constraints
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



