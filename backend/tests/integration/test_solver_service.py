"""
Integration tests for solver service.
"""
import sys
import os
import numpy as np
import pytest

# Add project root to path
project_root = os.path.dirname(os.path.dirname(os.path.dirname(__file__)))
if project_root not in sys.path:
    sys.path.insert(0, project_root)

from backend.services.solver_service import SolverService
from tests.fixtures.sample_data import get_small_problem, get_medium_problem


class TestSolverService:
    """Test solver service integration."""
    
    def test_solve_small_problem(self):
        """Test solving a small problem."""
        problem_data = get_small_problem()
        service = SolverService()
        
        result = service.solve(
            assets=list(range(problem_data['n_assets'])),
            expected_returns=problem_data['expected_returns'],
            covariance_matrix=problem_data['covariance'],
            constraints=problem_data['constraints'],
            solver_options={'max_nodes': 50, 'time_limit': 10.0}
        )
        
        assert result is not None
        assert 'status' in result
        assert result['status'] in ['optimal', 'feasible', 'time_limit', 'node_limit']
        
        if 'solution' in result:
            solution = np.array(result['solution'])
            assert len(solution) == problem_data['n_assets']
            assert np.allclose(np.sum(solution), 1.0, atol=1e-3)
            assert np.all(solution >= -1e-6)  # Allow small numerical errors
    
    def test_solve_with_factor_model(self):
        """Test solving with factor model."""
        from tests.fixtures.sample_data import get_factor_model_problem
        
        problem_data = get_factor_model_problem()
        service = SolverService()
        
        result = service.solve(
            assets=list(range(problem_data['n_assets'])),
            expected_returns=problem_data['expected_returns'],
            covariance_matrix=None,
            factor_model=problem_data['factor_model'],
            constraints=problem_data['constraints'],
            solver_options={'max_nodes': 50, 'time_limit': 10.0}
        )
        
        assert result is not None
        assert 'status' in result
    
    def test_solve_with_constraints(self):
        """Test solving with various constraints."""
        problem_data = get_small_problem()
        
        # Add sector constraints
        constraints = problem_data['constraints'].copy()
        constraints['sector'] = {
            'sector_mapping': {'sector1': [0, 1], 'sector2': [2, 3, 4]},
            'sector_caps': {'sector1': 0.5}
        }
        
        service = SolverService()
        result = service.solve(
            assets=list(range(problem_data['n_assets'])),
            expected_returns=problem_data['expected_returns'],
            covariance_matrix=problem_data['covariance'],
            constraints=constraints,
            solver_options={'max_nodes': 50, 'time_limit': 10.0}
        )
        
        assert result is not None
        assert 'status' in result



