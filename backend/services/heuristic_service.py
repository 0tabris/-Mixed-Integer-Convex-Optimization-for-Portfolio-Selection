"""
Heuristic service for portfolio optimization.
"""
import sys
import os
import numpy as np
from typing import Dict, List, Optional
import logging

# Add project root to path
project_root = os.path.dirname(os.path.dirname(os.path.dirname(__file__)))
if project_root not in sys.path:
    sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.dirname(__file__))))

from backend.src.heuristics.rounding import RoundingHeuristic
from backend.src.heuristics.local_search import LocalSearch
from backend.src.heuristics.greedy import GreedyConstruction
from backend.src.heuristics.repair import FeasibilityRepair
from backend.src.solver.relaxation import ConvexRelaxation

logger = logging.getLogger(__name__)


class HeuristicService:
    """
    Service for running heuristics to find feasible solutions quickly.
    """
    
    def __init__(self):
        """Initialize heuristic service."""
        pass
    
    def run_all_heuristics(self, problem_data: Dict,
                          relaxation_result: Optional[Dict] = None) -> Dict:
        """
        Run all heuristics and return best solution.
        
        Args:
            problem_data: Problem data dictionary
            relaxation_result: Optional pre-computed relaxation result
            
        Returns:
            Best solution from all heuristics
        """
        solutions = []
        
        # 1. Rounding heuristics
        logger.info("Running rounding heuristics...")
        rounding = RoundingHeuristic(problem_data)
        
        # Simple rounding
        simple_result = rounding.simple_rounding(relaxation_result)
        if simple_result.get('status') == 'optimal':
            solutions.append({
                'method': 'simple_rounding',
                'objective_value': simple_result['objective_value'],
                'weights': simple_result['weights'],
                'selection': simple_result.get('selection'),
                'result': simple_result
            })
        
        # Iterative rounding
        iterative_result = rounding.iterative_rounding()
        if iterative_result.get('status') == 'optimal':
            solutions.append({
                'method': 'iterative_rounding',
                'objective_value': iterative_result['objective_value'],
                'weights': iterative_result['weights'],
                'selection': iterative_result.get('selection'),
                'result': iterative_result
            })
        
        # Rounding with cardinality repair
        if relaxation_result:
            repair_result = rounding.round_with_cardinality_repair(relaxation_result)
            if repair_result.get('status') == 'optimal':
                solutions.append({
                    'method': 'rounding_with_repair',
                    'objective_value': repair_result['objective_value'],
                    'weights': repair_result['weights'],
                    'selection': repair_result.get('selection'),
                    'result': repair_result
                })
        
        # 2. Greedy construction
        logger.info("Running greedy construction...")
        greedy = GreedyConstruction(problem_data)
        
        # Greedy selection
        greedy_result = greedy.greedy_selection()
        if greedy_result.get('status') == 'optimal':
            solutions.append({
                'method': 'greedy',
                'objective_value': greedy_result['objective_value'],
                'weights': greedy_result['weights'],
                'selection': greedy_result.get('selection'),
                'result': greedy_result
            })
        
        # Greedy with constraints
        greedy_const_result = greedy.greedy_with_constraints()
        if greedy_const_result.get('status') == 'optimal':
            solutions.append({
                'method': 'greedy_with_constraints',
                'objective_value': greedy_const_result['objective_value'],
                'weights': greedy_const_result['weights'],
                'selection': greedy_const_result.get('selection'),
                'result': greedy_const_result
            })
        
        # 3. Local search (if we have initial solutions)
        logger.info("Running local search...")
        local_search = LocalSearch(problem_data)
        
        # Apply local search to best rounding solution
        if solutions:
            best_rounding = min(solutions, key=lambda x: x['objective_value'])
            if best_rounding.get('weights') is not None and best_rounding.get('selection') is not None:
                swap_result = local_search.swap_heuristic(
                    best_rounding['weights'],
                    best_rounding['selection']
                )
                if swap_result.get('status') == 'optimal':
                    solutions.append({
                        'method': 'local_search_swap',
                        'objective_value': swap_result['objective_value'],
                        'weights': swap_result['weights'],
                        'selection': swap_result.get('selection'),
                        'result': swap_result
                    })
        
        # Find best solution
        if solutions:
            best_solution = min(solutions, key=lambda x: x['objective_value'])
            
            return {
                'status': 'success',
                'best_solution': {
                    'method': best_solution['method'],
                    'objective_value': float(best_solution['objective_value']),
                    'weights': best_solution['weights'].tolist() if isinstance(best_solution['weights'], np.ndarray) else best_solution['weights'],
                    'selection': best_solution['selection'].tolist() if isinstance(best_solution['selection'], np.ndarray) else best_solution['selection']
                },
                'all_solutions': [
                    {
                        'method': s['method'],
                        'objective_value': float(s['objective_value'])
                    }
                    for s in solutions
                ],
                'num_solutions': len(solutions)
            }
        else:
            return {
                'status': 'failed',
                'error': 'No feasible solutions found',
                'all_solutions': []
            }
    
    def run_heuristic(self, problem_data: Dict, heuristic_name: str,
                     **kwargs) -> Dict:
        """
        Run a specific heuristic.
        
        Args:
            problem_data: Problem data dictionary
            heuristic_name: Name of heuristic to run
            **kwargs: Additional arguments for heuristic
            
        Returns:
            Heuristic result
        """
        if heuristic_name == 'simple_rounding':
            rounding = RoundingHeuristic(problem_data)
            result = rounding.simple_rounding(kwargs.get('relaxation_result'))
            
        elif heuristic_name == 'iterative_rounding':
            rounding = RoundingHeuristic(problem_data)
            result = rounding.iterative_rounding(
                max_iterations=kwargs.get('max_iterations', 10)
            )
            
        elif heuristic_name == 'greedy':
            greedy = GreedyConstruction(problem_data)
            result = greedy.greedy_selection(
                method=kwargs.get('method', 'risk_adjusted')
            )
            
        elif heuristic_name == 'swap':
            local_search = LocalSearch(problem_data)
            result = local_search.swap_heuristic(
                kwargs['weights'],
                kwargs['selection'],
                max_iterations=kwargs.get('max_iterations', 100)
            )
            
        elif heuristic_name == 'two_opt':
            local_search = LocalSearch(problem_data)
            result = local_search.two_opt(
                kwargs['weights'],
                kwargs['selection'],
                max_iterations=kwargs.get('max_iterations', 50)
            )
            
        elif heuristic_name == 'repair':
            repair = FeasibilityRepair(problem_data)
            result = repair.repair_solution(
                kwargs['weights'],
                kwargs['selection']
            )
            
        else:
            return {
                'status': 'error',
                'error': f'Unknown heuristic: {heuristic_name}'
            }
        
        # Format result
        if result.get('status') == 'optimal' and result.get('weights') is not None:
            selection = result.get('selection')
            if isinstance(selection, np.ndarray):
                selection = selection.tolist()
            
            return {
                'status': 'success',
                'method': heuristic_name,
                'objective_value': float(result['objective_value']),
                'weights': result['weights'].tolist() if isinstance(result['weights'], np.ndarray) else result['weights'],
                'selection': selection
            }
        else:
            return {
                'status': result.get('status', 'failed'),
                'error': result.get('error', 'Heuristic failed'),
                'method': heuristic_name
            }
    
    def get_heuristic_info(self) -> Dict:
        """
        Get information about available heuristics.
        
        Returns:
            Heuristic information dictionary
        """
        return {
            'available_heuristics': [
                {
                    'name': 'simple_rounding',
                    'description': 'Simple rounding of fractional solutions',
                    'type': 'rounding'
                },
                {
                    'name': 'iterative_rounding',
                    'description': 'Iterative rounding of most confident variables',
                    'type': 'rounding'
                },
                {
                    'name': 'greedy',
                    'description': 'Greedy construction of portfolio',
                    'type': 'construction'
                },
                {
                    'name': 'swap',
                    'description': 'Local search with asset swaps',
                    'type': 'local_search'
                },
                {
                    'name': 'two_opt',
                    'description': '2-opt local search',
                    'type': 'local_search'
                },
                {
                    'name': 'repair',
                    'description': 'Feasibility restoration',
                    'type': 'repair'
                }
            ]
        }

