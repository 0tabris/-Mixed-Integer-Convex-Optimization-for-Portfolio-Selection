"""
Sector constraints implementation for portfolio optimization.
"""
import numpy as np
from typing import Dict, List, Optional, Tuple
import cvxpy as cp


class SectorConstraints:
    """
    Handles sector constraints: caps and floors.
    """
    
    def __init__(self, sector_mapping: Dict[str, List[int]],
                 sector_caps: Optional[Dict[str, float]] = None,
                 sector_floors: Optional[Dict[str, float]] = None):
        """
        Initialize sector constraints.
        
        Args:
            sector_mapping: Dictionary mapping sector names to asset indices
                e.g., {'Technology': [0, 1, 2], 'Finance': [3, 4]}
            sector_caps: Maximum weight per sector
                e.g., {'Technology': 0.3, 'Finance': 0.25}
            sector_floors: Minimum weight per sector
                e.g., {'Technology': 0.1, 'Finance': 0.05}
        """
        self.sector_mapping = sector_mapping
        self.sector_caps = sector_caps or {}
        self.sector_floors = sector_floors or {}
        
        # Validate sector mapping
        self._validate_mapping()
    
    def _validate_mapping(self):
        """Validate sector mapping consistency."""
        all_indices = set()
        for sector, indices in self.sector_mapping.items():
            for idx in indices:
                if idx in all_indices:
                    raise ValueError(f"Asset {idx} appears in multiple sectors")
                all_indices.add(idx)
    
    def get_sector_constraints(self, w: cp.Variable) -> List[cp.Constraint]:
        """
        Get sector constraint expressions.
        
        Args:
            w: Weight variables
            
        Returns:
            List of sector constraints
        """
        constraints = []
        
        # Sector caps: Σᵢ∈S wᵢ ≤ Cₛ
        for sector, cap in self.sector_caps.items():
            if sector in self.sector_mapping:
                sector_indices = self.sector_mapping[sector]
                if sector_indices:
                    sector_weight = cp.sum([w[i] for i in sector_indices])
                    constraints.append(sector_weight <= cap)
        
        # Sector floors: Σᵢ∈S wᵢ ≥ Fₛ
        for sector, floor in self.sector_floors.items():
            if sector in self.sector_mapping:
                sector_indices = self.sector_mapping[sector]
                if sector_indices:
                    sector_weight = cp.sum([w[i] for i in sector_indices])
                    constraints.append(sector_weight >= floor)
        
        return constraints
    
    def check_sector_violations(self, weights: np.ndarray) -> Dict[str, Dict]:
        """
        Check sector constraint violations.
        
        Args:
            weights: Portfolio weights
            
        Returns:
            Dictionary of violations by sector
        """
        violations = {}
        
        # Check caps
        for sector, cap in self.sector_caps.items():
            if sector in self.sector_mapping:
                sector_indices = self.sector_mapping[sector]
                sector_weight = np.sum(weights[sector_indices])
                
                if sector_weight > cap + 1e-6:
                    violations[sector] = {
                        'type': 'cap_violation',
                        'limit': cap,
                        'actual': float(sector_weight),
                        'violation': float(sector_weight - cap)
                    }
        
        # Check floors
        for sector, floor in self.sector_floors.items():
            if sector in self.sector_mapping:
                sector_indices = self.sector_mapping[sector]
                sector_weight = np.sum(weights[sector_indices])
                
                if sector_weight < floor - 1e-6:
                    violations[sector] = {
                        'type': 'floor_violation',
                        'limit': floor,
                        'actual': float(sector_weight),
                        'violation': float(floor - sector_weight)
                    }
        
        return violations
    
    def get_sector_allocations(self, weights: np.ndarray) -> Dict[str, float]:
        """
        Get current sector allocations.
        
        Args:
            weights: Portfolio weights
            
        Returns:
            Dictionary of sector allocations
        """
        allocations = {}
        
        for sector, indices in self.sector_mapping.items():
            sector_weight = np.sum(weights[indices])
            allocations[sector] = float(sector_weight)
        
        return allocations
    
    def get_assets_by_sector(self, sector: str) -> List[int]:
        """
        Get asset indices for a sector.
        
        Args:
            sector: Sector name
            
        Returns:
            List of asset indices
        """
        return self.sector_mapping.get(sector, [])
    
    def get_sector_for_asset(self, asset_index: int) -> Optional[str]:
        """
        Get sector for a given asset.
        
        Args:
            asset_index: Asset index
            
        Returns:
            Sector name or None
        """
        for sector, indices in self.sector_mapping.items():
            if asset_index in indices:
                return sector
        return None
    
    @staticmethod
    def from_gics_classification(asset_names: List[str],
                                gics_data: Dict[str, str]) -> 'SectorConstraints':
        """
        Create sector constraints from GICS classification.
        
        Args:
            asset_names: List of asset names/tickers
            gics_data: Dictionary mapping asset names to GICS sectors
            
        Returns:
            SectorConstraints instance
        """
        sector_mapping = {}
        
        for i, asset in enumerate(asset_names):
            sector = gics_data.get(asset, 'Other')
            if sector not in sector_mapping:
                sector_mapping[sector] = []
            sector_mapping[sector].append(i)
        
        return SectorConstraints(sector_mapping)
    
    @staticmethod
    def from_dict(config: Dict) -> 'SectorConstraints':
        """
        Create SectorConstraints from configuration dictionary.
        
        Args:
            config: Dictionary with 'mapping', 'caps', 'floors'
            
        Returns:
            SectorConstraints instance
        """
        return SectorConstraints(
            sector_mapping=config.get('mapping', {}),
            sector_caps=config.get('caps', {}),
            sector_floors=config.get('floors', {})
        )



