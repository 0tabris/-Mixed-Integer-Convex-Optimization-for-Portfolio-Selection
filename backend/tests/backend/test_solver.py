"""
Tests for B&B solver.
"""
import sys
import os
import numpy as np
import pytest

# Add project root to path
project_root = os.path.dirname(os.path.dirname(os.path.dirname(__file__)))
if project_root not in sys.path:
    sys.path.insert(0, project_root)

from backend.src.solver.branch_bound import BranchAndBound, BBNode, NodeStatus
from backend.src.solver.relaxation import ConvexRelaxation
from tests.fixtures.sample_data import get_small_problem, get_known_solution_problem


class TestBranchAndBound:
    """Test Branch-and-Bound solver."""
    
    def test_bb_initialization(self):
        """Test B&B initialization."""
        problem_data = get_small_problem()
        
        relaxation = ConvexRelaxation(problem_data)
        bb = BranchAndBound(relaxation, max_nodes=100)
        
        assert bb.max_nodes == 100
        assert bb.root_node is not None
    
    def test_node_creation(self):
        """Test node creation."""
        problem_data = get_small_problem()
        relaxation = ConvexRelaxation(problem_data)
        bb = BranchAndBound(relaxation, max_nodes=100)
        
        node = BBNode(
            binary_vars={0: 0, 1: 1},
            lower_bound=0.0,
            upper_bound=1.0
        )
        
        assert node.binary_vars == {0: 0, 1: 1}
        assert node.lower_bound == 0.0
        assert node.upper_bound == 1.0
    
    def test_solve_small_problem(self):
        """Test solving a small problem."""
        problem_data = get_small_problem()
        
        relaxation = ConvexRelaxation(problem_data)
        bb = BranchAndBound(relaxation, max_nodes=50, time_limit=10.0)
        
        result = bb.solve()
        
        assert result is not None
        assert 'status' in result
        assert result['status'] in ['optimal', 'feasible', 'time_limit', 'node_limit']
    
    def test_branching_rule(self):
        """Test branching rule selection."""
        problem_data = get_small_problem()
        relaxation = ConvexRelaxation(problem_data)
        bb = BranchAndBound(relaxation, max_nodes=50)
        
        # Create a node with fractional solution
        node = BBNode(binary_vars={}, lower_bound=0.0, upper_bound=1.0)
        node.solution = np.array([0.3, 0.7, 0.5, 0.2, 0.8])
        
        # Test most fractional branching
        branch_var = bb._select_branching_variable(node, method='most_fractional')
        
        assert branch_var is not None
        assert 0 <= branch_var < problem_data['n_assets']
    
    def test_node_pruning(self):
        """Test node pruning."""
        problem_data = get_small_problem()
        relaxation = ConvexRelaxation(problem_data)
        bb = BranchAndBound(relaxation, max_nodes=50)
        
        # Create nodes
        node1 = BBNode(binary_vars={}, lower_bound=0.5, upper_bound=1.0)
        node2 = BBNode(binary_vars={}, lower_bound=0.8, upper_bound=1.0)
        
        # Set best known solution
        bb.best_solution = {'objective_value': 0.6}
        
        # Node 2 should be pruned (lower bound > best)
        should_prune = bb._should_prune(node2)
        assert should_prune is True
        
        # Node 1 should not be pruned
        should_prune = bb._should_prune(node1)
        assert should_prune is False
    
    def test_integer_solution_detection(self):
        """Test integer solution detection."""
        problem_data = get_small_problem()
        relaxation = ConvexRelaxation(problem_data)
        bb = BranchAndBound(relaxation, max_nodes=50)
        
        # Integer solution
        solution1 = np.array([0.0, 1.0, 0.0, 1.0, 0.0])
        assert bb._is_integer_solution(solution1, tolerance=1e-6) is True
        
        # Fractional solution
        solution2 = np.array([0.3, 0.7, 0.0, 1.0, 0.0])
        assert bb._is_integer_solution(solution2, tolerance=1e-6) is False



