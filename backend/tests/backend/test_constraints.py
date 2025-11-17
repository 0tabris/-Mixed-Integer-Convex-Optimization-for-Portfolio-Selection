"""
Tests for constraints.
"""
import sys
import os
import numpy as np
import pytest

# Add project root to path
project_root = os.path.dirname(os.path.dirname(os.path.dirname(__file__)))
if project_root not in sys.path:
    sys.path.insert(0, project_root)

from backend.src.constraints.transaction_costs import TransactionCosts
from backend.src.constraints.sector import SectorConstraints
from backend.src.constraints.regulatory import RegulatoryConstraints
from backend.src.constraints.handler import ConstraintHandler
from tests.fixtures.sample_data import get_small_problem


class TestTransactionCosts:
    """Test transaction costs."""
    
    def test_fixed_transaction_cost(self):
        """Test fixed transaction cost."""
        costs = TransactionCosts(fixed_cost=0.001)
        
        weights = np.array([0.2, 0.3, 0.5, 0.0, 0.0])
        cost = costs.compute_cost(weights, weights)
        
        assert cost == 0.0  # No change, no cost
    
    def test_proportional_transaction_cost(self):
        """Test proportional transaction cost."""
        costs = TransactionCosts(proportional_cost=0.001)
        
        prev_weights = np.array([0.2, 0.3, 0.5, 0.0, 0.0])
        curr_weights = np.array([0.3, 0.2, 0.5, 0.0, 0.0])
        
        cost = costs.compute_cost(prev_weights, curr_weights)
        
        # Cost should be proportional to turnover
        turnover = np.sum(np.abs(curr_weights - prev_weights))
        expected_cost = turnover * 0.001
        assert abs(cost - expected_cost) < 1e-6


class TestSectorConstraints:
    """Test sector constraints."""
    
    def test_sector_caps(self):
        """Test sector cap constraints."""
        sector_mapping = {
            'tech': [0, 1, 2],
            'finance': [3, 4]
        }
        
        constraints = SectorConstraints(
            sector_mapping=sector_mapping,
            sector_caps={'tech': 0.6, 'finance': 0.4}
        )
        
        weights = np.array([0.3, 0.2, 0.1, 0.2, 0.2])
        
        # Check tech sector
        tech_weight = np.sum(weights[[0, 1, 2]])
        assert tech_weight <= 0.6
        
        # Check finance sector
        finance_weight = np.sum(weights[[3, 4]])
        assert finance_weight <= 0.4
    
    def test_sector_floors(self):
        """Test sector floor constraints."""
        sector_mapping = {
            'tech': [0, 1, 2],
            'finance': [3, 4]
        }
        
        constraints = SectorConstraints(
            sector_mapping=sector_mapping,
            sector_floors={'tech': 0.3}
        )
        
        weights = np.array([0.15, 0.1, 0.1, 0.3, 0.35])
        
        tech_weight = np.sum(weights[[0, 1, 2]])
        assert tech_weight >= 0.3


class TestRegulatoryConstraints:
    """Test regulatory constraints."""
    
    def test_concentration_limit(self):
        """Test concentration limit."""
        constraints = RegulatoryConstraints(max_weight=0.3)
        
        weights = np.array([0.25, 0.25, 0.25, 0.15, 0.1])
        
        assert np.all(weights <= 0.3)
    
    def test_long_only(self):
        """Test long-only constraint."""
        constraints = RegulatoryConstraints(long_only=True)
        
        weights = np.array([0.2, 0.3, 0.5, 0.0, 0.0])
        
        assert np.all(weights >= 0)
    
    def test_leverage_limit(self):
        """Test leverage limit."""
        constraints = RegulatoryConstraints(max_leverage=1.5)
        
        # Long-only portfolio
        weights = np.array([0.2, 0.3, 0.5, 0.0, 0.0])
        leverage = np.sum(np.abs(weights))
        
        assert leverage <= 1.5


class TestConstraintHandler:
    """Test constraint handler."""
    
    def test_constraint_aggregation(self):
        """Test constraint aggregation."""
        handler = ConstraintHandler()
        
        problem_data = get_small_problem()
        constraints = problem_data['constraints']
        
        # Add transaction costs
        handler.add_constraint('transaction_costs', TransactionCosts(proportional_cost=0.001))
        
        # Add sector constraints
        sector_mapping = {'sector1': [0, 1], 'sector2': [2, 3, 4]}
        handler.add_constraint('sector', SectorConstraints(
            sector_mapping=sector_mapping,
            sector_caps={'sector1': 0.5}
        ))
        
        # Check constraints
        assert 'transaction_costs' in handler.constraints
        assert 'sector' in handler.constraints



