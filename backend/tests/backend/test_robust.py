"""
Tests for robust optimization.
"""
import sys
import os
import numpy as np
import pytest

# Add project root to path
project_root = os.path.dirname(os.path.dirname(os.path.dirname(__file__)))
if project_root not in sys.path:
    sys.path.insert(0, project_root)

from backend.src.robust.uncertainty_sets import EllipsoidalUncertainty, PolyhedralUncertainty
from backend.src.robust.formulations import RobustFormulation
from tests.fixtures.sample_data import get_small_problem


class TestUncertaintySets:
    """Test uncertainty sets."""
    
    def test_ellipsoidal_uncertainty(self):
        """Test ellipsoidal uncertainty set."""
        n = 5
        nominal = np.array([0.1, 0.12, 0.08, 0.15, 0.09])
        shape_matrix = 0.1 * np.eye(n)
        
        uncertainty = EllipsoidalUncertainty(nominal, shape_matrix)
        
        assert uncertainty.nominal.shape == (n,)
        assert uncertainty.shape_matrix.shape == (n, n)
    
    def test_ellipsoidal_worst_case(self):
        """Test worst-case computation for ellipsoidal."""
        n = 5
        nominal = np.array([0.1, 0.12, 0.08, 0.15, 0.09])
        shape_matrix = 0.1 * np.eye(n)
        
        uncertainty = EllipsoidalUncertainty(nominal, shape_matrix)
        
        direction = np.array([1.0, 0.0, 0.0, 0.0, 0.0])
        worst_case = uncertainty.worst_case(direction)
        
        assert worst_case.shape == (n,)
        assert worst_case[0] < nominal[0]  # Worst case should be lower
    
    def test_polyhedral_uncertainty(self):
        """Test polyhedral uncertainty set."""
        n = 5
        nominal = np.array([0.1, 0.12, 0.08, 0.15, 0.09])
        budget = 1.0
        deviations = 0.05 * np.ones(n)
        
        uncertainty = PolyhedralUncertainty(
            nominal, budget=budget, deviations=deviations
        )
        
        assert uncertainty.nominal.shape == (n,)
        assert uncertainty.budget == budget
        assert len(uncertainty.deviations) == n
    
    def test_polyhedral_worst_case(self):
        """Test worst-case computation for polyhedral."""
        n = 5
        nominal = np.array([0.1, 0.12, 0.08, 0.15, 0.09])
        budget = 1.0
        deviations = 0.05 * np.ones(n)
        
        uncertainty = PolyhedralUncertainty(
            nominal, budget=budget, deviations=deviations
        )
        
        direction = np.array([1.0, 0.0, 0.0, 0.0, 0.0])
        worst_case = uncertainty.worst_case(direction)
        
        assert worst_case.shape == (n,)


class TestRobustFormulation:
    """Test robust formulations."""
    
    def test_robust_formulation_creation(self):
        """Test creating robust formulation."""
        problem_data = get_small_problem()
        
        formulation = RobustFormulation(problem_data)
        
        assert formulation.n == problem_data['n_assets']
        assert formulation.expected_returns.shape == (problem_data['n_assets'],)
    
    def test_set_returns_uncertainty(self):
        """Test setting returns uncertainty."""
        problem_data = get_small_problem()
        formulation = RobustFormulation(problem_data)
        
        formulation.set_returns_uncertainty(
            'ellipsoidal',
            radius=0.1
        )
        
        assert formulation.returns_uncertainty is not None
        assert isinstance(formulation.returns_uncertainty, EllipsoidalUncertainty)
    
    def test_set_covariance_uncertainty(self):
        """Test setting covariance uncertainty."""
        problem_data = get_small_problem()
        formulation = RobustFormulation(problem_data)
        
        formulation.set_covariance_uncertainty(radius=0.05)
        
        assert formulation.covariance_uncertainty is not None
    
    def test_build_robust_problem(self):
        """Test building robust problem."""
        problem_data = get_small_problem()
        formulation = RobustFormulation(problem_data)
        
        formulation.set_returns_uncertainty('ellipsoidal', radius=0.1)
        
        import cvxpy as cp
        n = problem_data['n_assets']
        w = cp.Variable(n)
        z = cp.Variable(n, boolean=True)
        
        problem_dict = formulation.build_robust_problem(w, z)
        
        assert problem_dict is not None
        assert 'problem' in problem_dict
        assert 'variables' in problem_dict



