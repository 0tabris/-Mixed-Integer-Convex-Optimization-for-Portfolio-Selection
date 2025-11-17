"""
Regulatory constraints implementation for portfolio optimization.
"""
import numpy as np
from typing import Dict, List, Optional, Tuple
import cvxpy as cp


class RegulatoryConstraints:
    """
    Handles regulatory constraints: concentration limits, long-only, leverage, ESG.
    """
    
    def __init__(self, max_weight: Optional[float] = None,
                 long_only: bool = True,
                 leverage_limit: Optional[float] = None,
                 esg_scores: Optional[np.ndarray] = None,
                 esg_threshold: Optional[float] = None):
        """
        Initialize regulatory constraints.
        
        Args:
            max_weight: Maximum weight per asset (concentration limit)
            long_only: Whether portfolio is long-only (w_i >= 0)
            leverage_limit: Maximum leverage (sum of absolute weights)
            esg_scores: ESG scores for each asset (n,)
            esg_threshold: Minimum ESG score threshold
        """
        self.max_weight = max_weight
        self.long_only = long_only
        self.leverage_limit = leverage_limit
        self.esg_scores = esg_scores
        self.esg_threshold = esg_threshold
    
    def get_regulatory_constraints(self, w: cp.Variable) -> List[cp.Constraint]:
        """
        Get regulatory constraint expressions.
        
        Args:
            w: Weight variables
            
        Returns:
            List of regulatory constraints
        """
        constraints = []
        
        # Long-only constraint: w_i >= 0
        if self.long_only:
            constraints.append(w >= 0)
        
        # Concentration limits: w_i <= L
        if self.max_weight is not None:
            constraints.append(w <= self.max_weight)
        
        # Leverage limit: Σᵢ |wᵢ| <= Lₑᵥ
        if self.leverage_limit is not None:
            if self.long_only:
                # For long-only, leverage = sum of weights
                constraints.append(cp.sum(w) <= self.leverage_limit)
            else:
                # For long-short, need absolute values
                # Use auxiliary variables: |w_i| <= u_i, sum(u_i) <= leverage_limit
                n = len(w)
                u = cp.Variable(n, name='abs_weights')
                constraints.append(cp.sum(u) <= self.leverage_limit)
                constraints.append(w <= u)
                constraints.append(-w <= u)
        
        # ESG constraint: weighted average ESG >= threshold
        if self.esg_scores is not None and self.esg_threshold is not None:
            # Σᵢ (ESG_i * w_i) >= threshold
            esg_weighted = self.esg_scores @ w
            constraints.append(esg_weighted >= self.esg_threshold)
        
        return constraints
    
    def check_regulatory_violations(self, weights: np.ndarray) -> Dict[str, Dict]:
        """
        Check regulatory constraint violations.
        
        Args:
            weights: Portfolio weights
            
        Returns:
            Dictionary of violations
        """
        violations = {}
        
        # Concentration limit violation
        if self.max_weight is not None:
            max_w = np.max(weights)
            if max_w > self.max_weight + 1e-6:
                violations['concentration'] = {
                    'limit': self.max_weight,
                    'max_weight': float(max_w),
                    'violation': float(max_w - self.max_weight),
                    'asset': int(np.argmax(weights))
                }
        
        # Long-only violation
        if self.long_only:
            negative = np.where(weights < -1e-6)[0]
            if len(negative) > 0:
                violations['long_only'] = {
                    'negative_weights': negative.tolist(),
                    'min_weight': float(np.min(weights))
                }
        
        # Leverage violation
        if self.leverage_limit is not None:
            if self.long_only:
                leverage = np.sum(weights)
            else:
                leverage = np.sum(np.abs(weights))
            
            if leverage > self.leverage_limit + 1e-6:
                violations['leverage'] = {
                    'limit': self.leverage_limit,
                    'actual': float(leverage),
                    'violation': float(leverage - self.leverage_limit)
                }
        
        # ESG violation
        if self.esg_scores is not None and self.esg_threshold is not None:
            esg_weighted = np.sum(self.esg_scores * weights)
            if esg_weighted < self.esg_threshold - 1e-6:
                violations['esg'] = {
                    'threshold': self.esg_threshold,
                    'actual': float(esg_weighted),
                    'violation': float(self.esg_threshold - esg_weighted)
                }
        
        return violations
    
    def get_esg_score(self, weights: np.ndarray) -> float:
        """
        Compute weighted average ESG score.
        
        Args:
            weights: Portfolio weights
            
        Returns:
            Weighted average ESG score
        """
        if self.esg_scores is None:
            return 0.0
        
        return float(np.sum(self.esg_scores * weights))
    
    def get_leverage(self, weights: np.ndarray) -> float:
        """
        Compute portfolio leverage.
        
        Args:
            weights: Portfolio weights
            
        Returns:
            Leverage (sum of absolute weights)
        """
        if self.long_only:
            return float(np.sum(weights))
        else:
            return float(np.sum(np.abs(weights)))
    
    @staticmethod
    def from_dict(config: Dict, n_assets: int) -> 'RegulatoryConstraints':
        """
        Create RegulatoryConstraints from configuration dictionary.
        
        Args:
            config: Dictionary with constraint specifications
            n_assets: Number of assets
            
        Returns:
            RegulatoryConstraints instance
        """
        esg_scores = None
        if 'esg_scores' in config:
            esg = config['esg_scores']
            if isinstance(esg, (list, np.ndarray)):
                esg_scores = np.array(esg)
            elif isinstance(esg, (int, float)):
                esg_scores = np.full(n_assets, float(esg))
        
        return RegulatoryConstraints(
            max_weight=config.get('max_weight'),
            long_only=config.get('long_only', True),
            leverage_limit=config.get('leverage_limit'),
            esg_scores=esg_scores,
            esg_threshold=config.get('esg_threshold')
        )



