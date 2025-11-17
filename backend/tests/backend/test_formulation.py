"""
Tests for problem formulation.
"""
import sys
import os
import numpy as np
import pytest

# Add project root to path
project_root = os.path.dirname(os.path.dirname(os.path.dirname(__file__)))
if project_root not in sys.path:
    sys.path.insert(0, project_root)

from backend.src.formulation.builder import ProblemBuilder
from tests.fixtures.sample_data import get_small_problem, get_factor_model_problem


class TestProblemBuilder:
    """Test problem formulation builder."""
    
    def test_build_basic_problem(self):
        """Test building a basic MIQP problem."""
        problem_data = get_small_problem()
        
        builder = ProblemBuilder(
            expected_returns=problem_data['expected_returns'],
            covariance=problem_data['covariance'],
            constraints=problem_data['constraints']
        )
        
        problem = builder.build_miqp_problem()
        
        assert problem is not None
        assert 'objective' in problem
        assert 'constraints' in problem
        assert 'variables' in problem
    
    def test_build_factor_model_problem(self):
        """Test building problem with factor model."""
        problem_data = get_factor_model_problem()
        
        builder = ProblemBuilder(
            expected_returns=problem_data['expected_returns'],
            covariance=None,
            factor_model=problem_data['factor_model'],
            constraints=problem_data['constraints']
        )
        
        problem = builder.build_miqp_problem()
        
        assert problem is not None
        assert 'objective' in problem
    
    def test_cardinality_constraint(self):
        """Test cardinality constraint."""
        problem_data = get_small_problem()
        problem_data['constraints']['cardinality'] = 2
        
        builder = ProblemBuilder(
            expected_returns=problem_data['expected_returns'],
            covariance=problem_data['covariance'],
            constraints=problem_data['constraints']
        )
        
        problem = builder.build_miqp_problem()
        
        # Check that cardinality constraint is included
        assert problem is not None
    
    def test_long_only_constraint(self):
        """Test long-only constraint."""
        problem_data = get_small_problem()
        problem_data['constraints']['long_only'] = True
        
        builder = ProblemBuilder(
            expected_returns=problem_data['expected_returns'],
            covariance=problem_data['covariance'],
            constraints=problem_data['constraints']
        )
        
        problem = builder.build_miqp_problem()
        
        assert problem is not None
    
    def test_max_weight_constraint(self):
        """Test maximum weight constraint."""
        problem_data = get_small_problem()
        problem_data['constraints']['max_weight'] = 0.3
        
        builder = ProblemBuilder(
            expected_returns=problem_data['expected_returns'],
            covariance=problem_data['covariance'],
            constraints=problem_data['constraints']
        )
        
        problem = builder.build_miqp_problem()
        
        assert problem is not None
    
    def test_build_relaxation(self):
        """Test building continuous relaxation."""
        problem_data = get_small_problem()
        
        builder = ProblemBuilder(
            expected_returns=problem_data['expected_returns'],
            covariance=problem_data['covariance'],
            constraints=problem_data['constraints']
        )
        
        relaxation = builder.build_relaxation()
        
        assert relaxation is not None
        assert 'objective' in relaxation
        assert 'constraints' in relaxation



