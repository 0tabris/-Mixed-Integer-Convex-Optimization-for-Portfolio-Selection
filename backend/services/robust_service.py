"""
Robust optimization service.
"""
import sys
import os
import numpy as np
from typing import Dict, Optional, List
import logging

# Add project root to path
project_root = os.path.dirname(os.path.dirname(os.path.dirname(__file__)))
if project_root not in sys.path:
    sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.dirname(__file__))))

from backend.src.robust.solver import RobustSolver
from backend.src.robust.formulations import RobustFormulation
from backend.services.solver_service import SolverService

logger = logging.getLogger(__name__)


class RobustService:
    """
    Service for robust portfolio optimization.
    """
    
    def __init__(self):
        """Initialize robust service."""
        self.solver_service = SolverService()
    
    def solve_robust(self, problem_data: Dict,
                    robust_config: Dict,
                    solver_options: Optional[Dict] = None) -> Dict:
        """
        Solve robust portfolio optimization problem.
        
        Args:
            problem_data: Problem data dictionary
            robust_config: Robust optimization configuration
                - returns_uncertainty: {type, radius/budget, ...}
                - covariance_uncertainty: {radius}
            solver_options: Solver configuration options
            
        Returns:
            Solution dictionary
        """
        try:
            # Initialize robust solver
            robust_solver = RobustSolver(problem_data, robust_config)
            
            # Solve robust problem
            logger.info("Solving robust optimization problem")
            result = robust_solver.solve_robust_miqp(solver_options)
            
            logger.info(f"Robust solver completed with status: {result['status']}")
            
            # Format result
            formatted_result = {
                'status': result['status'],
                'objective_value': float(result['objective_value']) if result.get('objective_value') is not None else None,
                'weights': result['weights'].tolist() if result.get('weights') is not None else None,
                'selection': result['selection'].tolist() if isinstance(result.get('selection'), np.ndarray) else result.get('selection'),
                'robust_config': robust_config
            }
            
            return formatted_result
            
        except Exception as e:
            logger.error(f"Error in robust solver: {str(e)}", exc_info=True)
            return {
                'status': 'error',
                'error': str(e),
                'objective_value': None,
                'weights': None
            }
    
    def compare_robust_nominal(self, problem_data: Dict,
                               robust_config: Dict) -> Dict:
        """
        Compare robust and nominal solutions.
        
        Args:
            problem_data: Problem data dictionary
            robust_config: Robust optimization configuration
            
        Returns:
            Comparison dictionary
        """
        try:
            # Solve nominal problem
            logger.info("Solving nominal problem")
            nominal_result = self.solver_service.solve(problem_data)
            
            # Solve robust problem
            logger.info("Solving robust problem")
            robust_solver = RobustSolver(problem_data, robust_config)
            robust_result = robust_solver.solve_robust_miqp()
            
            # Compare
            comparison = robust_solver.compare_with_nominal(nominal_result)
            
            return {
                'nominal': {
                    'status': nominal_result['status'],
                    'objective_value': nominal_result.get('objective_value'),
                    'weights': nominal_result.get('solution')
                },
                'robust': {
                    'status': robust_result['status'],
                    'objective_value': robust_result.get('objective_value'),
                    'weights': robust_result.get('weights')
                },
                'comparison': comparison
            }
            
        except Exception as e:
            logger.error(f"Error in comparison: {str(e)}", exc_info=True)
            return {
                'status': 'error',
                'error': str(e)
            }
    
    def sensitivity_analysis(self, problem_data: Dict,
                             robust_config: Dict,
                             uncertainty_levels: List[float]) -> Dict:
        """
        Perform sensitivity analysis on uncertainty levels.
        
        Args:
            problem_data: Problem data dictionary
            robust_config: Base robust configuration
            uncertainty_levels: List of uncertainty levels to test
            
        Returns:
            Sensitivity analysis results
        """
        results = []
        
        for level in uncertainty_levels:
            # Modify robust config with new uncertainty level
            modified_config = robust_config.copy()
            
            if 'returns_uncertainty' in modified_config:
                if 'radius' in modified_config['returns_uncertainty']:
                    modified_config['returns_uncertainty']['radius'] = level
                elif 'budget' in modified_config['returns_uncertainty']:
                    modified_config['returns_uncertainty']['budget'] = level
            
            if 'covariance_uncertainty' in modified_config:
                modified_config['covariance_uncertainty']['radius'] = level
            
            # Solve robust problem
            try:
                robust_solver = RobustSolver(problem_data, modified_config)
                result = robust_solver.solve_robust_relaxation()
                
                results.append({
                    'uncertainty_level': level,
                    'objective_value': result.get('objective_value'),
                    'status': result.get('status')
                })
            except Exception as e:
                logger.warning(f"Failed at uncertainty level {level}: {str(e)}")
                results.append({
                    'uncertainty_level': level,
                    'error': str(e)
                })
        
        return {
            'sensitivity_analysis': results,
            'uncertainty_levels': uncertainty_levels
        }
    
    def get_robust_info(self) -> Dict:
        """
        Get information about robust optimization capabilities.
        
        Returns:
            Information dictionary
        """
        return {
            'name': 'Robust Portfolio Optimization',
            'version': '1.0.0',
            'uncertainty_sets': [
                'Ellipsoidal (returns)',
                'Polyhedral (returns, budget of uncertainty)',
                'Covariance (Frobenius norm)'
            ],
            'formulations': [
                'Robust return constraint',
                'Robust risk minimization',
                'Worst-case optimization'
            ],
            'features': [
                'Tractable reformulations',
                'MIQP/MISOCP compatible',
                'Sensitivity analysis',
                'Comparison with nominal'
            ]
        }



