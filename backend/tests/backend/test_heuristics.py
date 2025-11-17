"""
Tests for heuristics.
"""
import sys
import os
import numpy as np
import pytest

# Add project root to path
project_root = os.path.dirname(os.path.dirname(os.path.dirname(__file__)))
if project_root not in sys.path:
    sys.path.insert(0, project_root)

from backend.src.heuristics.rounding import SimpleRounding, IterativeRounding
from backend.src.heuristics.local_search import SwapLocalSearch
from backend.src.heuristics.greedy import GreedySelection
from tests.fixtures.sample_data import get_small_problem


class TestRoundingHeuristics:
    """Test rounding heuristics."""
    
    def test_simple_rounding(self):
        """Test simple rounding heuristic."""
        problem_data = get_small_problem()
        
        # Fractional solution
        fractional = np.array([0.3, 0.7, 0.2, 0.8, 0.0])
        
        rounding = SimpleRounding()
        rounded = rounding.round(fractional, problem_data['constraints'])
        
        assert len(rounded) == problem_data['n_assets']
        assert np.allclose(np.sum(rounded), 1.0, atol=1e-6)
        assert np.all(rounded >= 0)
    
    def test_iterative_rounding(self):
        """Test iterative rounding heuristic."""
        problem_data = get_small_problem()
        
        fractional = np.array([0.3, 0.7, 0.2, 0.8, 0.0])
        
        rounding = IterativeRounding()
        rounded = rounding.round(fractional, problem_data['constraints'])
        
        assert len(rounded) == problem_data['n_assets']
        assert np.allclose(np.sum(rounded), 1.0, atol=1e-6)
        assert np.all(rounded >= 0)
        
        # Check cardinality constraint
        cardinality = problem_data['constraints'].get('cardinality', problem_data['n_assets'])
        assert np.sum(rounded > 1e-6) <= cardinality


class TestLocalSearch:
    """Test local search heuristics."""
    
    def test_swap_local_search(self):
        """Test swap local search."""
        problem_data = get_small_problem()
        
        # Initial solution
        initial = np.zeros(problem_data['n_assets'])
        initial[:3] = 1.0 / 3
        
        local_search = SwapLocalSearch()
        improved = local_search.improve(
            initial,
            problem_data['expected_returns'],
            problem_data['covariance'],
            problem_data['constraints']
        )
        
        assert len(improved) == problem_data['n_assets']
        assert np.allclose(np.sum(improved), 1.0, atol=1e-6)
        assert np.all(improved >= 0)


class TestGreedyHeuristics:
    """Test greedy heuristics."""
    
    def test_greedy_selection(self):
        """Test greedy selection heuristic."""
        problem_data = get_small_problem()
        
        greedy = GreedySelection()
        solution = greedy.solve(
            problem_data['expected_returns'],
            problem_data['covariance'],
            problem_data['constraints']
        )
        
        assert solution is not None
        assert len(solution) == problem_data['n_assets']
        assert np.allclose(np.sum(solution), 1.0, atol=1e-6)
        assert np.all(solution >= 0)
        
        # Check cardinality
        cardinality = problem_data['constraints'].get('cardinality', problem_data['n_assets'])
        assert np.sum(solution > 1e-6) <= cardinality



