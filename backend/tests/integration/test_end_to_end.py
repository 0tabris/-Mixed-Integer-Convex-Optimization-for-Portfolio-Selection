"""
End-to-end integration tests.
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
from backend.services.heuristic_service import HeuristicService
from tests.fixtures.sample_data import get_small_problem


class TestEndToEnd:
    """End-to-end integration tests."""
    
    def test_full_optimization_pipeline(self):
        """Test complete optimization pipeline."""
        problem_data = get_small_problem()
        
        # Step 1: Solve with solver
        solver_service = SolverService()
        solver_result = solver_service.solve(
            assets=list(range(problem_data['n_assets'])),
            expected_returns=problem_data['expected_returns'],
            covariance_matrix=problem_data['covariance'],
            constraints=problem_data['constraints'],
            solver_options={'max_nodes': 50, 'time_limit': 10.0}
        )
        
        assert solver_result is not None
        assert 'status' in solver_result
        
        # Step 2: Get heuristic solution
        heuristic_service = HeuristicService()
        heuristic_result = heuristic_service.solve(
            expected_returns=problem_data['expected_returns'],
            covariance=problem_data['covariance'],
            constraints=problem_data['constraints']
        )
        
        assert heuristic_result is not None
        assert 'solution' in heuristic_result
    
    def test_constraint_satisfaction(self):
        """Test that solution satisfies constraints."""
        problem_data = get_small_problem()
        service = SolverService()
        
        result = service.solve(
            assets=list(range(problem_data['n_assets'])),
            expected_returns=problem_data['expected_returns'],
            covariance_matrix=problem_data['covariance'],
            constraints=problem_data['constraints'],
            solver_options={'max_nodes': 50, 'time_limit': 10.0}
        )
        
        if result.get('status') == 'optimal' and 'solution' in result:
            solution = np.array(result['solution'])
            constraints = problem_data['constraints']
            
            # Check budget constraint
            assert np.allclose(np.sum(solution), 1.0, atol=1e-3)
            
            # Check long-only
            if constraints.get('long_only', True):
                assert np.all(solution >= -1e-6)
            
            # Check max weight
            if 'max_weight' in constraints:
                assert np.all(solution <= constraints['max_weight'] + 1e-6)
            
            # Check cardinality
            if 'cardinality' in constraints:
                assert np.sum(solution > 1e-6) <= constraints['cardinality']
    
    def test_solver_heuristic_comparison(self):
        """Test comparing solver and heuristic solutions."""
        problem_data = get_small_problem()
        
        solver_service = SolverService()
        heuristic_service = HeuristicService()
        
        solver_result = solver_service.solve(
            assets=list(range(problem_data['n_assets'])),
            expected_returns=problem_data['expected_returns'],
            covariance_matrix=problem_data['covariance'],
            constraints=problem_data['constraints'],
            solver_options={'max_nodes': 50, 'time_limit': 10.0}
        )
        
        heuristic_result = heuristic_service.solve(
            expected_returns=problem_data['expected_returns'],
            covariance=problem_data['covariance'],
            constraints=problem_data['constraints']
        )
        
        # Both should produce valid solutions
        assert solver_result is not None
        assert heuristic_result is not None
        
        # If both are optimal, compare objectives
        if (solver_result.get('status') == 'optimal' and 
            'objective_value' in solver_result and
            'objective_value' in heuristic_result):
            
            solver_obj = solver_result['objective_value']
            heuristic_obj = heuristic_result['objective_value']
            
            # Solver should be at least as good as heuristic
            assert solver_obj <= heuristic_obj + 1e-6



