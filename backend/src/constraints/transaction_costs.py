"""
Transaction costs implementation for portfolio optimization.
"""
import numpy as np
from typing import Dict, List, Optional, Tuple
import cvxpy as cp


class TransactionCosts:
    """
    Handles transaction costs: fixed and proportional.
    """
    
    def __init__(self, fixed_costs: Optional[np.ndarray] = None,
                 proportional_costs: Optional[np.ndarray] = None,
                 initial_weights: Optional[np.ndarray] = None):
        """
        Initialize transaction costs.
        
        Args:
            fixed_costs: Fixed cost per asset if traded (n,)
            proportional_costs: Proportional cost per unit traded (n,)
            initial_weights: Initial portfolio weights w⁰ (n,)
        """
        self.fixed_costs = fixed_costs
        self.proportional_costs = proportional_costs
        self.initial_weights = initial_weights if initial_weights is not None else np.zeros(0)
        self.n = len(fixed_costs) if fixed_costs is not None else len(proportional_costs) if proportional_costs is not None else 0
    
    def add_fixed_costs_to_objective(self, z: cp.Variable, 
                                    cost_multiplier: float = 1.0) -> cp.Expression:
        """
        Add fixed transaction costs to objective.
        
        Fixed cost: cᵢᶠ · zᵢ (cost if asset i is selected/traded)
        
        Args:
            z: Binary selection variables
            cost_multiplier: Multiplier for costs (to balance with risk)
            
        Returns:
            Cost expression to add to objective
        """
        if self.fixed_costs is None:
            return 0.0
        
        # Fixed cost: sum of cᵢᶠ * zᵢ
        fixed_cost = cost_multiplier * (self.fixed_costs @ z)
        return fixed_cost
    
    def add_proportional_costs_to_objective(self, w: cp.Variable,
                                          z: cp.Variable,
                                          cost_multiplier: float = 1.0) -> cp.Expression:
        """
        Add proportional transaction costs to objective.
        
        Proportional cost: cᵢᵖ · |wᵢ - wᵢ⁰|
        Handled using binary variables for absolute value.
        
        Args:
            w: Weight variables
            z: Binary selection variables (used for reformulation)
            cost_multiplier: Multiplier for costs
            
        Returns:
            Cost expression to add to objective
        """
        if self.proportional_costs is None or len(self.initial_weights) == 0:
            return 0.0
        
        n = len(w)
        cost = 0.0
        
        # For each asset, we need to model |w_i - w_i^0|
        # We use binary variables: y_i^+ and y_i^- for positive and negative parts
        # |w_i - w_i^0| = y_i^+ + y_i^-
        # w_i - w_i^0 = y_i^+ - y_i^-
        # y_i^+, y_i^- >= 0
        
        # Create auxiliary variables for absolute value
        y_plus = cp.Variable(n, name='trade_positive')
        y_minus = cp.Variable(n, name='trade_negative')
        
        # Constraints: w_i - w_i^0 = y_i^+ - y_i^-
        # This will be added to the problem constraints
        self._proportional_aux_vars = {
            'y_plus': y_plus,
            'y_minus': y_minus
        }
        
        # Cost: sum of c_i^p * (y_i^+ + y_i^-)
        proportional_cost = cost_multiplier * (self.proportional_costs @ (y_plus + y_minus))
        
        return proportional_cost, y_plus, y_minus
    
    def get_proportional_cost_constraints(self, w: cp.Variable,
                                        y_plus: cp.Variable,
                                        y_minus: cp.Variable) -> List[cp.Constraint]:
        """
        Get constraints for proportional cost reformulation.
        
        Args:
            w: Weight variables
            y_plus: Positive trade variables
            y_minus: Negative trade variables
            
        Returns:
            List of constraints
        """
        constraints = []
        
        if len(self.initial_weights) > 0:
            # w_i - w_i^0 = y_i^+ - y_i^-
            constraints.append(w - self.initial_weights == y_plus - y_minus)
            
            # Non-negativity
            constraints.append(y_plus >= 0)
            constraints.append(y_minus >= 0)
        
        return constraints
    
    def compute_total_cost(self, weights: np.ndarray,
                          selection: np.ndarray) -> Dict[str, float]:
        """
        Compute total transaction costs for a solution.
        
        Args:
            weights: Final portfolio weights
            selection: Binary selection vector
            
        Returns:
            Dictionary with cost breakdown
        """
        total_fixed = 0.0
        total_proportional = 0.0
        
        # Fixed costs
        if self.fixed_costs is not None:
            total_fixed = np.sum(self.fixed_costs * selection)
        
        # Proportional costs
        if self.proportional_costs is not None and len(self.initial_weights) > 0:
            trades = np.abs(weights - self.initial_weights)
            total_proportional = np.sum(self.proportional_costs * trades)
        
        total_cost = total_fixed + total_proportional
        
        return {
            'fixed_cost': float(total_fixed),
            'proportional_cost': float(total_proportional),
            'total_cost': float(total_cost)
        }
    
    def create_cost_objective(self, w: cp.Variable, z: cp.Variable,
                             cost_multiplier: float = 1.0) -> Tuple[cp.Expression, List[cp.Constraint]]:
        """
        Create complete cost objective with all constraints.
        
        Args:
            w: Weight variables
            z: Binary selection variables
            cost_multiplier: Multiplier for costs
            
        Returns:
            Tuple of (cost expression, additional constraints)
        """
        cost = 0.0
        constraints = []
        
        # Fixed costs
        if self.fixed_costs is not None:
            cost += self.add_fixed_costs_to_objective(z, cost_multiplier)
        
        # Proportional costs
        if self.proportional_costs is not None and len(self.initial_weights) > 0:
            n = len(w)
            y_plus = cp.Variable(n, name='trade_positive')
            y_minus = cp.Variable(n, name='trade_negative')
            
            cost += cost_multiplier * (self.proportional_costs @ (y_plus + y_minus))
            constraints.extend(self.get_proportional_cost_constraints(w, y_plus, y_minus))
        
        return cost, constraints
    
    @staticmethod
    def from_dict(cost_config: Dict, n_assets: int,
                 initial_weights: Optional[np.ndarray] = None) -> 'TransactionCosts':
        """
        Create TransactionCosts from configuration dictionary.
        
        Args:
            cost_config: Dictionary with 'fixed' and/or 'proportional' costs
            n_assets: Number of assets
            initial_weights: Initial portfolio weights
            
        Returns:
            TransactionCosts instance
        """
        fixed_costs = None
        proportional_costs = None
        
        if 'fixed' in cost_config:
            fixed = cost_config['fixed']
            if isinstance(fixed, (int, float)):
                fixed_costs = np.full(n_assets, float(fixed))
            else:
                fixed_costs = np.array(fixed)
        
        if 'proportional' in cost_config:
            prop = cost_config['proportional']
            if isinstance(prop, (int, float)):
                proportional_costs = np.full(n_assets, float(prop))
            else:
                proportional_costs = np.array(prop)
        
        return TransactionCosts(
            fixed_costs=fixed_costs,
            proportional_costs=proportional_costs,
            initial_weights=initial_weights
        )



