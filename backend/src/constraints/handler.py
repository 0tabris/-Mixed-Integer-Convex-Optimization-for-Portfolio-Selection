"""
Constraint handler for portfolio optimization.
"""
import numpy as np
from typing import Dict, List, Optional, Tuple
import cvxpy as cp

from backend.src.constraints.transaction_costs import TransactionCosts
from backend.src.constraints.sector import SectorConstraints
from backend.src.constraints.regulatory import RegulatoryConstraints


class ConstraintHandler:
    """
    Handles all constraint types and provides unified interface.
    """
    
    def __init__(self, n_assets: int,
                 transaction_costs: Optional[TransactionCosts] = None,
                 sector_constraints: Optional[SectorConstraints] = None,
                 regulatory_constraints: Optional[RegulatoryConstraints] = None):
        """
        Initialize constraint handler.
        
        Args:
            n_assets: Number of assets
            transaction_costs: Transaction costs handler
            sector_constraints: Sector constraints handler
            regulatory_constraints: Regulatory constraints handler
        """
        self.n_assets = n_assets
        self.transaction_costs = transaction_costs
        self.sector_constraints = sector_constraints
        self.regulatory_constraints = regulatory_constraints
    
    def get_all_constraints(self, w: cp.Variable, z: Optional[cp.Variable] = None) -> List[cp.Constraint]:
        """
        Get all constraints for the problem.
        
        Args:
            w: Weight variables
            z: Binary selection variables (optional)
            
        Returns:
            List of all constraints
        """
        constraints = []
        
        # Regulatory constraints
        if self.regulatory_constraints:
            constraints.extend(self.regulatory_constraints.get_regulatory_constraints(w))
        
        # Sector constraints
        if self.sector_constraints:
            constraints.extend(self.sector_constraints.get_sector_constraints(w))
        
        # Transaction cost constraints (if proportional costs)
        if self.transaction_costs and self.transaction_costs.proportional_costs is not None:
            if len(self.transaction_costs.initial_weights) > 0:
                # Create auxiliary variables for proportional costs
                n = len(w)
                y_plus = cp.Variable(n, name='trade_positive')
                y_minus = cp.Variable(n, name='trade_negative')
                constraints.extend(
                    self.transaction_costs.get_proportional_cost_constraints(w, y_plus, y_minus)
                )
        
        return constraints
    
    def add_cost_to_objective(self, w: cp.Variable, z: cp.Variable,
                              cost_multiplier: float = 1.0) -> Tuple[cp.Expression, List[cp.Constraint]]:
        """
        Add transaction costs to objective.
        
        Args:
            w: Weight variables
            z: Binary selection variables
            cost_multiplier: Multiplier for costs
            
        Returns:
            Tuple of (cost expression, additional constraints)
        """
        if self.transaction_costs is None:
            return 0.0, []
        
        return self.transaction_costs.create_cost_objective(w, z, cost_multiplier)
    
    def check_all_violations(self, weights: np.ndarray,
                           selection: Optional[np.ndarray] = None) -> Dict[str, Dict]:
        """
        Check all constraint violations.
        
        Args:
            weights: Portfolio weights
            selection: Binary selection vector (optional)
            
        Returns:
            Dictionary of all violations
        """
        violations = {}
        
        # Regulatory violations
        if self.regulatory_constraints:
            reg_violations = self.regulatory_constraints.check_regulatory_violations(weights)
            violations.update(reg_violations)
        
        # Sector violations
        if self.sector_constraints:
            sector_violations = self.sector_constraints.check_sector_violations(weights)
            if sector_violations:
                violations['sector'] = sector_violations
        
        # Transaction cost constraints (usually no violations, just costs)
        # But we can check if selection is consistent with weights
        if selection is not None:
            # Check if weights are zero when selection is zero
            inconsistent = np.any((selection == 0) & (np.abs(weights) > 1e-6))
            if inconsistent:
                violations['selection_consistency'] = {
                    'inconsistent_indices': np.where(
                        (selection == 0) & (np.abs(weights) > 1e-6)
                    )[0].tolist()
                }
        
        return violations
    
    def is_feasible(self, weights: np.ndarray,
                   selection: Optional[np.ndarray] = None) -> bool:
        """
        Check if solution is feasible.
        
        Args:
            weights: Portfolio weights
            selection: Binary selection vector (optional)
            
        Returns:
            True if feasible, False otherwise
        """
        violations = self.check_all_violations(weights, selection)
        return len(violations) == 0
    
    def get_constraint_branching_priority(self, z_solution: np.ndarray) -> Optional[int]:
        """
        Get variable to branch on based on constraint violations.
        
        Args:
            z_solution: Current fractional solution of selection variables
            
        Returns:
            Index of variable to branch on, or None
        """
        # Priority: branch on variables that violate cardinality constraints
        # This is a simple heuristic - can be extended
        
        # For now, return None (use default branching)
        return None
    
    def aggregate_constraints(self, constraints: List[cp.Constraint]) -> List[cp.Constraint]:
        """
        Aggregate and simplify constraints.
        
        Args:
            constraints: List of constraints
            
        Returns:
            Simplified list of constraints
        """
        # For now, just return constraints as-is
        # Could implement constraint aggregation logic here
        return constraints
    
    def get_constraint_info(self) -> Dict:
        """
        Get information about all constraints.
        
        Returns:
            Dictionary with constraint information
        """
        info = {
            'n_assets': self.n_assets,
            'has_transaction_costs': self.transaction_costs is not None,
            'has_sector_constraints': self.sector_constraints is not None,
            'has_regulatory_constraints': self.regulatory_constraints is not None
        }
        
        if self.transaction_costs:
            info['transaction_costs'] = {
                'has_fixed': self.transaction_costs.fixed_costs is not None,
                'has_proportional': self.transaction_costs.proportional_costs is not None
            }
        
        if self.sector_constraints:
            info['sector_constraints'] = {
                'n_sectors': len(self.sector_constraints.sector_mapping),
                'has_caps': len(self.sector_constraints.sector_caps) > 0,
                'has_floors': len(self.sector_constraints.sector_floors) > 0
            }
        
        if self.regulatory_constraints:
            info['regulatory_constraints'] = {
                'long_only': self.regulatory_constraints.long_only,
                'max_weight': self.regulatory_constraints.max_weight,
                'leverage_limit': self.regulatory_constraints.leverage_limit,
                'has_esg': self.regulatory_constraints.esg_scores is not None
            }
        
        return info
    
    @staticmethod
    def from_dict(config: Dict, n_assets: int,
                 initial_weights: Optional[np.ndarray] = None) -> 'ConstraintHandler':
        """
        Create ConstraintHandler from configuration dictionary.
        
        Args:
            config: Dictionary with constraint configurations
            n_assets: Number of assets
            initial_weights: Initial portfolio weights
            
        Returns:
            ConstraintHandler instance
        """
        transaction_costs = None
        if 'transaction_costs' in config:
            transaction_costs = TransactionCosts.from_dict(
                config['transaction_costs'],
                n_assets,
                initial_weights
            )
        
        sector_constraints = None
        if 'sector' in config:
            sector_constraints = SectorConstraints.from_dict(config['sector'])
        
        regulatory_constraints = None
        if 'regulatory' in config:
            regulatory_constraints = RegulatoryConstraints.from_dict(
                config['regulatory'],
                n_assets
            )
        
        return ConstraintHandler(
            n_assets=n_assets,
            transaction_costs=transaction_costs,
            sector_constraints=sector_constraints,
            regulatory_constraints=regulatory_constraints
        )



