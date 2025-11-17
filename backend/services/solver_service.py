"""
Solver service for portfolio optimization.
"""
import sys
import os
import numpy as np
from typing import Dict, Optional, List

# Add project root to path
project_root = os.path.dirname(os.path.dirname(os.path.dirname(__file__)))
if project_root not in sys.path:
    sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.dirname(__file__))))

from backend.src.solver.branch_bound import BranchAndBound
from backend.src.solver.relaxation import ConvexRelaxation
from config import settings
import logging

logger = logging.getLogger(__name__)


class SolverService:
    """
    Service for solving portfolio optimization problems.
    """
    
    def __init__(self):
        """Initialize solver service."""
        self.solver_config = {
            'use_sparse': True,
            'branching_rule': 'most_fractional',  # or 'strong_branching', 'pseudo_cost'
            'node_selection': 'best_bound',  # or 'depth_first'
            'time_limit': settings.SOLVER_TIME_LIMIT,
            'node_limit': settings.SOLVER_MAX_ITERATIONS,
            'optimality_tolerance': settings.SOLVER_OPTIMALITY_TOLERANCE
        }
    
    def preprocess_problem(self, problem_data: Dict) -> Dict:
        """
        Preprocess problem data.
        
        Args:
            problem_data: Raw problem data
            
        Returns:
            Preprocessed problem data
        """
        # Validate and normalize data
        processed = problem_data.copy()
        
        # Ensure covariance is numpy array
        if 'covariance' in processed:
            if isinstance(processed['covariance'], dict):
                # Factor model
                processed['covariance']['factor'] = np.array(processed['covariance']['factor'])
                processed['covariance']['diagonal'] = np.array(processed['covariance']['diagonal'])
            else:
                processed['covariance'] = np.array(processed['covariance'])
        
        # Ensure expected returns is numpy array
        if 'expected_returns' in processed:
            processed['expected_returns'] = np.array(processed['expected_returns'])
        
        # Set default constraints
        if 'constraints' not in processed:
            processed['constraints'] = {}
        
        constraints = processed['constraints']
        
        # Default values
        constraints.setdefault('long_only', True)
        constraints.setdefault('big_m', 1.0)
        constraints.setdefault('cardinality', len(processed['expected_returns']))
        constraints.setdefault('max_weight', 1.0)
        
        return processed
    
    def solve(self, problem_data: Dict, solver_options: Optional[Dict] = None) -> Dict:
        """
        Solve portfolio optimization problem.
        
        Args:
            problem_data: Problem data dictionary containing:
                - covariance: covariance matrix or factor model
                - expected_returns: expected returns vector
                - constraints: constraint specifications
            solver_options: Optional solver configuration overrides
            
        Returns:
            Solution dictionary with:
                - status: Solution status
                - objective_value: Objective value
                - solution: Optimal weights
                - stats: Solver statistics
        """
        try:
            # Preprocess problem
            processed_data = self.preprocess_problem(problem_data)
            
            # Merge solver options
            config = self.solver_config.copy()
            if solver_options:
                config.update(solver_options)
            
            # Initialize solver
            solver = BranchAndBound(processed_data, config)
            
            # Solve
            logger.info("Starting branch-and-bound solver")
            result = solver.solve(
                time_limit=config['time_limit'],
                node_limit=config['node_limit']
            )
            
            logger.info(f"Solver completed with status: {result['status']}")
            logger.info(f"Nodes explored: {result['stats']['nodes_explored']}")
            logger.info(f"Optimality gap: {result.get('gap', 'N/A')}%")
            
            # Format result
            formatted_result = {
                'status': result['status'],
                'objective_value': float(result['objective_value']) if result['objective_value'] is not None else None,
                'solution': result['solution'].tolist() if result['solution'] is not None else None,
                'stats': {
                    'nodes_explored': result['stats']['nodes_explored'],
                    'nodes_pruned': result['stats']['nodes_pruned'],
                    'nodes_created': result['stats']['nodes_created'],
                    'time_elapsed': result['stats']['time_elapsed'],
                    'optimality_gap': result.get('gap', None)
                }
            }
            
            return formatted_result
            
        except Exception as e:
            logger.error(f"Error in solver: {str(e)}", exc_info=True)
            return {
                'status': 'error',
                'error': str(e),
                'objective_value': None,
                'solution': None
            }
    
    def solve_relaxation_only(self, problem_data: Dict) -> Dict:
        """
        Solve only the continuous relaxation (no branching).
        
        Args:
            problem_data: Problem data dictionary
            
        Returns:
            Relaxation solution
        """
        try:
            processed_data = self.preprocess_problem(problem_data)
            relaxation = ConvexRelaxation(processed_data)
            
            # Solve relaxation
            result = relaxation.solve_relaxation([])
            
            return {
                'status': result['status'],
                'objective_value': float(result['objective_value']) if result['objective_value'] is not None else None,
                'weights': result['weights'].tolist() if result['weights'] is not None else None,
                'selection': result['selection'].tolist() if result['selection'] is not None else None
            }
            
        except Exception as e:
            logger.error(f"Error in relaxation: {str(e)}", exc_info=True)
            return {
                'status': 'error',
                'error': str(e)
            }
    
    def get_solver_info(self) -> Dict:
        """
        Get solver information and capabilities.
        
        Returns:
            Solver information dictionary
        """
        return {
            'name': 'Branch-and-Bound Solver',
            'version': '1.0.0',
            'capabilities': [
                'Mixed-integer quadratic programming',
                'Cardinality constraints',
                'Sector constraints',
                'Transaction costs',
                'Perspective cuts',
                'Strong branching',
                'Pseudo-cost branching'
            ],
            'configuration': self.solver_config
        }

