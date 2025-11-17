"""
Portfolio optimization API endpoints.
"""
import sys
import os
import uuid
import numpy as np
from fastapi import APIRouter, HTTPException, BackgroundTasks
from typing import Dict, Optional
import logging

# Add project root to path
project_root = os.path.dirname(os.path.dirname(os.path.dirname(__file__)))
if project_root not in sys.path:
    sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.dirname(__file__))))

from backend.models.portfolio_request import PortfolioOptimizationRequest, SolverOptions
from backend.models.portfolio_response import (
    PortfolioOptimizationResponse, 
    SolutionStatus,
    PortfolioSolution,
    SolverStats,
    HeuristicSolution,
    JobStatus
)
from backend.services.solver_service import SolverService
from backend.services.heuristic_service import HeuristicService
from backend.src.formulation.builder import ProblemBuilder

logger = logging.getLogger(__name__)

router = APIRouter(prefix="/api/portfolio", tags=["portfolio"])

# In-memory job storage (in production, use Redis or database)
job_storage: Dict[str, Dict] = {}


def convert_risk_model(risk_model) -> Dict:
    """Convert risk model from request to solver format."""
    if risk_model.type == 'covariance':
        return np.array(risk_model.covariance)
    else:
        return {
            'factor': np.array(risk_model.factor),
            'diagonal': np.array(risk_model.diagonal)
        }


def convert_constraints(constraints, n_assets: int) -> Dict:
    """Convert constraints from request to solver format."""
    constraints_dict = {
        'cardinality': constraints.cardinality or n_assets,
        'big_m': constraints.big_m,
        'cost_multiplier': constraints.cost_multiplier
    }
    
    if constraints.return_target is not None:
        constraints_dict['return_target'] = constraints.return_target
    
    # Transaction costs
    if constraints.transaction_costs:
        constraints_dict['transaction_costs'] = {
            'fixed': constraints.transaction_costs.fixed,
            'proportional': constraints.transaction_costs.proportional
        }
        if constraints.transaction_costs.initial_weights:
            constraints_dict['initial_weights'] = np.array(
                constraints.transaction_costs.initial_weights
            )
    
    # Sector constraints
    if constraints.sector:
        constraints_dict['sector'] = {
            'mapping': constraints.sector.mapping,
            'caps': constraints.sector.caps or {},
            'floors': constraints.sector.floors or {}
        }
    
    # Regulatory constraints
    if constraints.regulatory:
        reg = constraints.regulatory
        constraints_dict['regulatory'] = {
            'max_weight': reg.max_weight,
            'long_only': reg.long_only,
            'leverage_limit': reg.leverage_limit,
            'esg_scores': reg.esg_scores,
            'esg_threshold': reg.esg_threshold
        }
        constraints_dict['long_only'] = reg.long_only
    
    return constraints_dict


@router.post("/optimize", response_model=PortfolioOptimizationResponse)
async def optimize_portfolio(
    request: PortfolioOptimizationRequest,
    background_tasks: BackgroundTasks
):
    """
    Optimize portfolio with mixed-integer constraints.
    
    Returns optimal portfolio weights and selected assets.
    """
    try:
        # Convert request to solver format
        n_assets = len(request.expected_returns)
        
        problem_data = {
            'expected_returns': np.array(request.expected_returns),
            'covariance': convert_risk_model(request.risk_model),
            'constraints': convert_constraints(request.constraints, n_assets)
        }
        
        # Validate problem
        builder = ProblemBuilder(problem_data)
        is_valid, errors = builder.validate_problem()
        if not is_valid:
            raise HTTPException(
                status_code=400,
                detail=f"Invalid problem: {', '.join(errors)}"
            )
        
        # Initialize services
        solver_service = SolverService()
        heuristic_service = HeuristicService()
        
        # Run heuristics if requested
        heuristic_result = None
        if request.use_heuristics:
            try:
                heuristic_result = heuristic_service.run_all_heuristics(problem_data)
            except Exception as e:
                logger.warning(f"Heuristics failed: {str(e)}")
        
        # Convert solver options
        solver_options = None
        if request.solver_options:
            solver_options = request.solver_options
        elif hasattr(request, 'solver_options') and request.solver_options:
            solver_options = request.solver_options
        
        # Solve optimization problem
        solver_result = solver_service.solve(problem_data, solver_options)
        
        # Build response
        solution = None
        if solver_result.get('status') != 'error':
            stats = solver_result.get('stats', {})
            solution = PortfolioSolution(
                status=SolutionStatus(solver_result['status']),
                objective_value=solver_result.get('objective_value'),
                weights=solver_result.get('solution'),
                selection=None,  # Could extract from solver if available
                stats=SolverStats(
                    nodes_explored=stats.get('nodes_explored', 0),
                    nodes_pruned=stats.get('nodes_pruned', 0),
                    nodes_created=stats.get('nodes_created', 0),
                    time_elapsed=stats.get('time_elapsed', 0.0),
                    optimality_gap=stats.get('optimality_gap')
                )
            )
        else:
            solution = PortfolioSolution(
                status=SolutionStatus.ERROR,
                error=solver_result.get('error', 'Unknown error')
            )
        
        # Build heuristic solution
        heuristic_solution = None
        if heuristic_result and heuristic_result.get('status') == 'success':
            best = heuristic_result['best_solution']
            heuristic_solution = HeuristicSolution(
                method=best['method'],
                objective_value=best['objective_value'],
                weights=best['weights'],
                selection=best.get('selection')
            )
        
        response = PortfolioOptimizationResponse(
            solution=solution,
            heuristic_solution=heuristic_solution,
            all_heuristic_solutions=heuristic_result.get('all_solutions') if heuristic_result else None
        )
        
        return response
        
    except HTTPException:
        raise
    except Exception as e:
        logger.error(f"Error in portfolio optimization: {str(e)}", exc_info=True)
        raise HTTPException(
            status_code=500,
            detail=f"Internal server error: {str(e)}"
        )


@router.post("/optimize/async", response_model=Dict[str, str])
async def optimize_portfolio_async(
    request: PortfolioOptimizationRequest,
    background_tasks: BackgroundTasks
):
    """
    Start async portfolio optimization.
    
    Returns job ID for status checking.
    """
    job_id = str(uuid.uuid4())
    
    # Store job
    job_storage[job_id] = {
        'status': 'pending',
        'request': request,
        'result': None,
        'error': None
    }
    
    # Process in background
    background_tasks.add_task(process_optimization_job, job_id, request)
    
    return {"job_id": job_id, "status": "pending"}


def process_optimization_job(job_id: str, request: PortfolioOptimizationRequest):
    """Process optimization job in background."""
    try:
        job_storage[job_id]['status'] = 'processing'
        
        # Convert and solve (same as sync endpoint)
        n_assets = len(request.expected_returns)
        problem_data = {
            'expected_returns': np.array(request.expected_returns),
            'covariance': convert_risk_model(request.risk_model),
            'constraints': convert_constraints(request.constraints, n_assets)
        }
        
        solver_service = SolverService()
        result = solver_service.solve(problem_data, request.solver_options)
        
        job_storage[job_id]['status'] = 'completed'
        job_storage[job_id]['result'] = result
        
    except Exception as e:
        logger.error(f"Error processing job {job_id}: {str(e)}", exc_info=True)
        job_storage[job_id]['status'] = 'failed'
        job_storage[job_id]['error'] = str(e)


@router.get("/status/{job_id}", response_model=JobStatus)
async def get_job_status(job_id: str):
    """Get status of async optimization job."""
    if job_id not in job_storage:
        raise HTTPException(status_code=404, detail="Job not found")
    
    job = job_storage[job_id]
    return JobStatus(
        job_id=job_id,
        status=job['status'],
        progress=None,  # Could compute based on solver progress
        message=None
    )


@router.get("/result/{job_id}", response_model=PortfolioOptimizationResponse)
async def get_job_result(job_id: str):
    """Get result of async optimization job."""
    if job_id not in job_storage:
        raise HTTPException(status_code=404, detail="Job not found")
    
    job = job_storage[job_id]
    
    if job['status'] == 'pending' or job['status'] == 'processing':
        raise HTTPException(
            status_code=202,
            detail="Job still processing"
        )
    
    if job['status'] == 'failed':
        raise HTTPException(
            status_code=500,
            detail=f"Job failed: {job.get('error', 'Unknown error')}"
        )
    
    # Convert result to response format
    result = job['result']
    solution = PortfolioSolution(
        status=SolutionStatus(result.get('status', 'error')),
        objective_value=result.get('objective_value'),
        weights=result.get('solution'),
        stats=SolverStats(**result.get('stats', {}))
    )
    
    return PortfolioOptimizationResponse(
        job_id=job_id,
        solution=solution
    )


@router.get("/info")
async def get_solver_info():
    """Get solver information and capabilities."""
    solver_service = SolverService()
    return solver_service.get_solver_info()

