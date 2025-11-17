"""
Benchmarking API endpoints.
"""
import sys
import os
from fastapi import APIRouter, HTTPException, BackgroundTasks
from typing import Dict, List, Optional
from pydantic import BaseModel
import logging
import uuid
import numpy as np

# Add project root to path
project_root = os.path.dirname(os.path.dirname(os.path.dirname(__file__)))
if project_root not in sys.path:
    sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.dirname(__file__))))

from backend.benchmarks.runner import BenchmarkRunner
from backend.benchmarks.generate_problems import ProblemGenerator

logger = logging.getLogger(__name__)

router = APIRouter(prefix="/api/benchmark", tags=["benchmark"])

# In-memory benchmark storage
benchmark_storage: Dict[str, Dict] = {}


class BenchmarkRequest(BaseModel):
    """Benchmark request model."""
    problem: Dict
    solvers: Optional[List[str]] = None
    solver_options: Optional[Dict] = None


def run_benchmark_task(benchmark_id: str, problem: Dict, solvers: List[str], solver_options: Optional[Dict]):
    """Background task to run benchmark."""
    try:
        runner = BenchmarkRunner()
        result = runner.run_benchmark(problem, solvers, solver_options)
        
        # Generate performance table
        performance_table = runner.generate_performance_table([result])
        
        benchmark_storage[benchmark_id].update({
            'status': 'completed',
            'results': result,
            'performance_table': performance_table
        })
    except Exception as e:
        logger.error(f"Error in benchmark task: {str(e)}", exc_info=True)
        benchmark_storage[benchmark_id].update({
            'status': 'error',
            'error': str(e)
        })


@router.post("/run")
async def run_benchmark(
    request: BenchmarkRequest,
    background_tasks: BackgroundTasks
):
    """
    Run benchmark on a problem.
    
    Returns benchmark ID for tracking.
    """
    try:
        benchmark_id = str(uuid.uuid4())
        
        # Default solvers
        solvers = request.solvers or ['custom']
        available_solvers = ['custom']
        
        # Check for commercial solvers
        from backend.benchmarks.commercial_solvers import UnifiedSolverInterface
        solver_interface = UnifiedSolverInterface()
        available_solvers.extend(solver_interface.get_available_solvers())
        
        # Filter to available solvers
        solvers = [s for s in solvers if s in available_solvers]
        if not solvers:
            solvers = ['custom']
        
        # Store benchmark
        benchmark_storage[benchmark_id] = {
            'status': 'running',
            'problem': request.problem,
            'solvers': solvers,
            'solver_options': request.solver_options or {}
        }
        
        # Run benchmark in background
        background_tasks.add_task(
            run_benchmark_task,
            benchmark_id,
            request.problem,
            solvers,
            request.solver_options
        )
        
        return {
            "benchmark_id": benchmark_id,
            "status": "running",
            "solvers": solvers,
            "message": "Benchmark started. Use GET /api/benchmark/results/{benchmark_id} to get results."
        }
    except Exception as e:
        logger.error(f"Error starting benchmark: {str(e)}", exc_info=True)
        raise HTTPException(status_code=500, detail=str(e))


@router.post("/compare")
async def compare_solvers(
    request: BenchmarkRequest,
    background_tasks: BackgroundTasks
):
    """
    Compare different solvers on the same problem.
    
    Returns comparison results.
    """
    try:
        benchmark_id = str(uuid.uuid4())
        
        # Get available solvers
        from backend.benchmarks.commercial_solvers import UnifiedSolverInterface
        solver_interface = UnifiedSolverInterface()
        available_solvers = ['custom'] + solver_interface.get_available_solvers()
        
        # Use requested solvers or all available
        solvers = request.solvers or available_solvers
        solvers = [s for s in solvers if s in available_solvers]
        
        # Store benchmark
        benchmark_storage[benchmark_id] = {
            'status': 'running',
            'problem': request.problem,
            'solvers': solvers,
            'solver_options': request.solver_options or {}
        }
        
        # Run benchmark in background
        background_tasks.add_task(
            run_benchmark_task,
            benchmark_id,
            request.problem,
            solvers,
            request.solver_options
        )
        
        return {
            "benchmark_id": benchmark_id,
            "status": "running",
            "solvers": solvers,
            "message": "Comparison started. Use GET /api/benchmark/results/{benchmark_id} to get results."
        }
    except Exception as e:
        logger.error(f"Error starting comparison: {str(e)}", exc_info=True)
        raise HTTPException(status_code=500, detail=str(e))


@router.get("/results/{benchmark_id}")
async def get_benchmark_results(benchmark_id: str):
    """
    Get benchmark comparison results.
    
    Returns performance comparison across solvers.
    """
    if benchmark_id not in benchmark_storage:
        raise HTTPException(status_code=404, detail="Benchmark not found")
    
    benchmark = benchmark_storage[benchmark_id]
    
    if benchmark['status'] == 'running':
        return {
            "benchmark_id": benchmark_id,
            "status": "running",
            "message": "Benchmark still running. Please check again later."
        }
    
    if benchmark['status'] == 'error':
        return {
            "benchmark_id": benchmark_id,
            "status": "error",
            "error": benchmark.get('error', 'Unknown error')
        }
    
    result = benchmark.get('results', {})
    performance_table = benchmark.get('performance_table', {})
    
    # Generate summary
    summary = {}
    if result and 'solvers' in result:
        solver_results = result['solvers']
        
        # Find fastest
        fastest = None
        fastest_time = float('inf')
        for solver, solver_result in solver_results.items():
            if solver_result.get('status') == 'optimal':
                time = solver_result.get('solution_time', float('inf'))
                if time < fastest_time:
                    fastest_time = time
                    fastest = solver
        
        # Find best objective
        best_obj = None
        best_solver = None
        for solver, solver_result in solver_results.items():
            if solver_result.get('status') == 'optimal':
                obj = solver_result.get('objective_value')
                if obj is not None and (best_obj is None or obj < best_obj):
                    best_obj = obj
                    best_solver = solver
        
        summary = {
            "fastest": fastest,
            "best_objective": best_solver,
            "total_solvers": len(solver_results),
            "successful_solvers": sum(1 for r in solver_results.values() if r.get('status') == 'optimal')
        }
    
    return {
        "benchmark_id": benchmark_id,
        "status": benchmark['status'],
        "solvers": benchmark['solvers'],
        "results": result,
        "performance_table": performance_table,
        "summary": summary
    }


@router.get("/results")
async def list_benchmarks():
    """List all benchmarks."""
    return {
        "benchmarks": [
            {
                "benchmark_id": bid,
                "status": b['status'],
                "solvers": b['solvers']
            }
            for bid, b in benchmark_storage.items()
        ]
    }

