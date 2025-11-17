"""
Benchmark runner for comparing solver performance.
"""
import sys
import os
import time
import psutil
import numpy as np
from typing import Dict, List, Optional
import logging
from datetime import datetime

# Add project root to path
project_root = os.path.dirname(os.path.dirname(__file__))
if project_root not in sys.path:
    sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.dirname(__file__))))

from backend.benchmarks.commercial_solvers import UnifiedSolverInterface
from backend.services.solver_service import SolverService

logger = logging.getLogger(__name__)


class BenchmarkRunner:
    """
    Run benchmarks on test problems.
    """
    
    def __init__(self):
        """Initialize benchmark runner."""
        self.solver_interface = UnifiedSolverInterface()
        self.custom_solver = SolverService()
        self.results = []
    
    def run_benchmark(self, problem: Dict,
                     solvers: Optional[List[str]] = None,
                     solver_options: Optional[Dict] = None) -> Dict:
        """
        Run benchmark on a single problem.
        
        Args:
            problem: Problem dictionary
            solvers: List of solver names to test
            solver_options: Solver options
            
        Returns:
            Benchmark results dictionary
        """
        if solvers is None:
            solvers = ['custom'] + self.solver_interface.get_available_solvers()
        
        results = {
            'problem_id': problem.get('problem_id', 'unknown'),
            'n_assets': problem['n_assets'],
            'timestamp': datetime.now().isoformat(),
            'solvers': {}
        }
        
        # Get optimal solution if available
        optimal_obj = None
        if 'optimal_solution' in problem:
            optimal_obj = problem['optimal_solution'].get('objective_value')
        
        for solver_name in solvers:
            solver_result = self._run_solver(solver_name, problem, solver_options)
            results['solvers'][solver_name] = solver_result
            
            # Compute optimality gap if optimal is known
            if optimal_obj is not None and solver_result.get('objective_value') is not None:
                gap = abs(solver_result['objective_value'] - optimal_obj) / abs(optimal_obj) * 100
                solver_result['optimality_gap_pct'] = gap
        
        self.results.append(results)
        return results
    
    def _run_solver(self, solver_name: str, problem: Dict,
                   solver_options: Optional[Dict]) -> Dict:
        """
        Run a single solver on a problem.
        
        Args:
            solver_name: Solver name
            problem: Problem dictionary
            solver_options: Solver options
            
        Returns:
            Solver result dictionary
        """
        result = {
            'solver': solver_name,
            'status': 'unknown'
        }
        
        # Monitor memory
        process = psutil.Process()
        mem_before = process.memory_info().rss / 1024 / 1024  # MB
        
        try:
            start_time = time.time()
            
            if solver_name == 'custom':
                # Use custom solver
                solution = self.custom_solver.solve(
                    assets=list(range(problem['n_assets'])),
                    expected_returns=np.array(problem['expected_returns']),
                    covariance_matrix=np.array(problem['covariance']) if problem.get('covariance') else None,
                    factor_model=problem.get('factor_model'),
                    constraints=problem.get('constraints', {}),
                    solver_options=solver_options or {}
                )
            else:
                # Use commercial solver
                solution = self.solver_interface.solve(
                    solver_name, problem, solver_options
                )
            
            elapsed_time = time.time() - start_time
            
            # Memory after
            mem_after = process.memory_info().rss / 1024 / 1024  # MB
            mem_used = mem_after - mem_before
            
            result.update({
                'status': solution.get('status', 'unknown'),
                'objective_value': solution.get('objective_value'),
                'solution_time': elapsed_time,
                'memory_used_mb': mem_used,
                'weights': solution.get('weights'),
                'selection': solution.get('selection'),
                'solver_status': solution.get('solver_status'),
                'error': solution.get('error')
            })
            
            # Additional metrics if available
            if 'nodes_explored' in solution:
                result['nodes_explored'] = solution['nodes_explored']
            if 'iterations' in solution:
                result['iterations'] = solution['iterations']
            
        except Exception as e:
            logger.error(f"Error running solver {solver_name}: {str(e)}", exc_info=True)
            result.update({
                'status': 'error',
                'error': str(e),
                'solution_time': time.time() - start_time if 'start_time' in locals() else None
            })
        
        return result
    
    def run_suite(self, problems: List[Dict],
                 solvers: Optional[List[str]] = None,
                 solver_options: Optional[Dict] = None) -> List[Dict]:
        """
        Run benchmark suite on multiple problems.
        
        Args:
            problems: List of problem dictionaries
            solvers: List of solver names
            solver_options: Solver options
            
        Returns:
            List of benchmark results
        """
        suite_results = []
        
        for i, problem in enumerate(problems):
            logger.info(f"Running benchmark {i+1}/{len(problems)}: {problem.get('problem_id', 'unknown')}")
            result = self.run_benchmark(problem, solvers, solver_options)
            suite_results.append(result)
        
        return suite_results
    
    def generate_performance_table(self, results: Optional[List[Dict]] = None) -> Dict:
        """
        Generate performance comparison table.
        
        Args:
            results: List of benchmark results (default: self.results)
            
        Returns:
            Performance table dictionary
        """
        if results is None:
            results = self.results
        
        if not results:
            return {'error': 'No results available'}
        
        # Aggregate statistics
        table = {
            'summary': {},
            'by_solver': {},
            'by_problem_size': {}
        }
        
        # Collect all solver names
        all_solvers = set()
        for result in results:
            all_solvers.update(result['solvers'].keys())
        
        # Aggregate by solver
        for solver in all_solvers:
            solver_results = []
            for result in results:
                if solver in result['solvers']:
                    solver_results.append(result['solvers'][solver])
            
            if solver_results:
                successful = [r for r in solver_results if r.get('status') == 'optimal']
                
                table['by_solver'][solver] = {
                    'total_problems': len(solver_results),
                    'successful': len(successful),
                    'success_rate': len(successful) / len(solver_results) * 100 if solver_results else 0,
                    'avg_time': np.mean([r.get('solution_time', 0) for r in successful]) if successful else None,
                    'median_time': np.median([r.get('solution_time', 0) for r in successful]) if successful else None,
                    'avg_memory_mb': np.mean([r.get('memory_used_mb', 0) for r in successful]) if successful else None,
                    'avg_gap_pct': np.mean([r.get('optimality_gap_pct', 0) for r in successful if 'optimality_gap_pct' in r]) if successful else None
                }
        
        # Aggregate by problem size
        by_size = {}
        for result in results:
            size = result['n_assets']
            if size not in by_size:
                by_size[size] = []
            by_size[size].append(result)
        
        for size, size_results in by_size.items():
            table['by_problem_size'][size] = {
                'n_problems': len(size_results),
                'solvers': {}
            }
            
            for solver in all_solvers:
                solver_size_results = []
                for result in size_results:
                    if solver in result['solvers']:
                        solver_size_results.append(result['solvers'][solver])
                
                if solver_size_results:
                    successful = [r for r in solver_size_results if r.get('status') == 'optimal']
                    table['by_problem_size'][size]['solvers'][solver] = {
                        'success_rate': len(successful) / len(solver_size_results) * 100 if solver_size_results else 0,
                        'avg_time': np.mean([r.get('solution_time', 0) for r in successful]) if successful else None
                    }
        
        return table
    
    def export_results(self, results: List[Dict], filename: str):
        """
        Export results to file.
        
        Args:
            results: List of benchmark results
            filename: Output filename
        """
        import json
        
        # Convert numpy types to native Python types
        def convert_to_json(obj):
            if isinstance(obj, np.ndarray):
                return obj.tolist()
            elif isinstance(obj, (np.integer, np.floating)):
                return obj.item()
            elif isinstance(obj, dict):
                return {k: convert_to_json(v) for k, v in obj.items()}
            elif isinstance(obj, list):
                return [convert_to_json(item) for item in obj]
            else:
                return obj
        
        json_results = convert_to_json(results)
        
        with open(filename, 'w') as f:
            json.dump(json_results, f, indent=2, default=str)
        
        logger.info(f"Exported {len(results)} benchmark results to {filename}")



