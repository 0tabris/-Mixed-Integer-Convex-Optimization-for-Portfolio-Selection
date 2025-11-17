"""
Greedy construction heuristics for portfolio optimization.
"""
import numpy as np
from typing import Dict, List, Optional, Tuple
import cvxpy as cp


class GreedyConstruction:
    """
    Greedy construction heuristic: build portfolio incrementally.
    """
    
    def __init__(self, problem_data: Dict):
        """
        Initialize greedy construction.
        
        Args:
            problem_data: Problem data dictionary
        """
        self.problem_data = problem_data
        self.covariance = problem_data.get('covariance')
        self.expected_returns = problem_data['expected_returns']
        self.constraints = problem_data.get('constraints', {})
        self.n = len(self.expected_returns)
    
    def greedy_selection(self, method: str = 'risk_adjusted') -> Dict:
        """
        Greedy asset selection.
        
        Args:
            method: Selection method
                - 'risk_adjusted': Best risk-adjusted return
                - 'sharpe': Highest Sharpe ratio
                - 'diversification': Best diversification benefit
                
        Returns:
            Constructed solution
        """
        K = self.constraints.get('cardinality', self.n)
        selected = []
        unselected = list(range(self.n))
        
        # Initialize selection vector
        selection = np.zeros(self.n, dtype=int)
        
        # Greedily add assets
        for _ in range(min(K, self.n)):
            if len(unselected) == 0:
                break
            
            best_asset = None
            best_score = -float('inf')
            
            for asset in unselected:
                # Try adding this asset
                test_selection = selection.copy()
                test_selection[asset] = 1
                
                # Optimize weights with this selection
                result = self._optimize_weights(test_selection)
                
                if result['status'] == 'optimal':
                    # Compute score based on method
                    if method == 'risk_adjusted':
                        # Risk-adjusted return: return / risk
                        risk = result['objective_value']
                        if risk > 1e-10:
                            return_val = self.expected_returns[asset]
                            score = return_val / np.sqrt(risk)
                        else:
                            score = -float('inf')
                    
                    elif method == 'sharpe':
                        # Sharpe-like ratio
                        risk = result['objective_value']
                        if risk > 1e-10:
                            portfolio_return = np.sum(self.expected_returns * result['weights'])
                            score = portfolio_return / np.sqrt(risk)
                        else:
                            score = -float('inf')
                    
                    elif method == 'diversification':
                        # Diversification benefit: negative of risk
                        score = -result['objective_value']
                    
                    else:
                        # Default: minimize risk
                        score = -result['objective_value']
                    
                    if score > best_score:
                        best_score = score
                        best_asset = asset
            
            if best_asset is not None:
                selected.append(best_asset)
                unselected.remove(best_asset)
                selection[best_asset] = 1
            else:
                break
        
        # Final optimization
        final_result = self._optimize_weights(selection)
        
        if final_result['status'] == 'optimal':
            return {
                'status': 'optimal',
                'objective_value': final_result['objective_value'],
                'weights': final_result['weights'],
                'selection': selection,
                'selected_assets': selected
            }
        else:
            return {
                'status': final_result['status'],
                'error': 'Final optimization failed',
                'solution': None
            }
    
    def greedy_with_constraints(self) -> Dict:
        """
        Greedy construction respecting constraints incrementally.
        
        Returns:
            Constructed solution
        """
        K = self.constraints.get('cardinality', self.n)
        selected = []
        unselected = list(range(self.n))
        selection = np.zeros(self.n, dtype=int)
        
        # Track constraint satisfaction
        sector_allocations = {}
        if 'sector_caps' in self.constraints:
            for sector in self.constraints['sector_caps']:
                sector_allocations[sector] = 0.0
        
        for _ in range(min(K, self.n)):
            if len(unselected) == 0:
                break
            
            best_asset = None
            best_score = -float('inf')
            
            for asset in unselected:
                # Check constraints before adding
                if not self._can_add_asset(asset, selected, sector_allocations):
                    continue
                
                # Try adding this asset
                test_selection = selection.copy()
                test_selection[asset] = 1
                
                result = self._optimize_weights(test_selection)
                
                if result['status'] == 'optimal':
                    # Score: risk-adjusted return
                    risk = result['objective_value']
                    if risk > 1e-10:
                        portfolio_return = np.sum(self.expected_returns * result['weights'])
                        score = portfolio_return / np.sqrt(risk)
                    else:
                        score = -float('inf')
                    
                    if score > best_score:
                        best_score = score
                        best_asset = asset
            
            if best_asset is not None:
                selected.append(best_asset)
                unselected.remove(best_asset)
                selection[best_asset] = 1
                
                # Update sector allocations
                if 'sector_mapping' in self.constraints:
                    for sector, assets in self.constraints['sector_mapping'].items():
                        if best_asset in assets:
                            sector_allocations[sector] += 1.0 / len(assets)
            else:
                break
        
        # Final optimization
        final_result = self._optimize_weights(selection)
        
        if final_result['status'] == 'optimal':
            return {
                'status': 'optimal',
                'objective_value': final_result['objective_value'],
                'weights': final_result['weights'],
                'selection': selection,
                'selected_assets': selected
            }
        else:
            return {
                'status': final_result['status'],
                'error': 'Final optimization failed',
                'solution': None
            }
    
    def _can_add_asset(self, asset: int, selected: List[int],
                      sector_allocations: Dict[str, float]) -> bool:
        """
        Check if asset can be added without violating constraints.
        
        Args:
            asset: Asset index
            selected: List of selected assets
            sector_allocations: Current sector allocations
            
        Returns:
            True if asset can be added
        """
        # Check cardinality
        K = self.constraints.get('cardinality', self.n)
        if len(selected) >= K:
            return False
        
        # Check sector caps
        if 'sector_caps' in self.constraints and 'sector_mapping' in self.constraints:
            for sector, assets in self.constraints['sector_mapping'].items():
                if asset in assets:
                    cap = self.constraints['sector_caps'].get(sector, 1.0)
                    if sector_allocations.get(sector, 0.0) >= cap:
                        return False
        
        return True
    
    def _optimize_weights(self, selection: np.ndarray) -> Dict:
        """
        Optimize weights given fixed selection.
        
        Args:
            selection: Binary selection vector
            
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



