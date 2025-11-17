"""
Pydantic models for portfolio optimization responses.
"""
from pydantic import BaseModel, Field
from typing import List, Optional, Dict
from enum import Enum


class SolutionStatus(str, Enum):
    """Solution status."""
    OPTIMAL = "optimal"
    FEASIBLE = "feasible"
    INFEASIBLE = "infeasible"
    NO_SOLUTION = "no_solution"
    ERROR = "error"
    PROCESSING = "processing"


class SolverStats(BaseModel):
    """Solver statistics."""
    nodes_explored: int = Field(0, description="Number of nodes explored")
    nodes_pruned: int = Field(0, description="Number of nodes pruned")
    nodes_created: int = Field(0, description="Number of nodes created")
    time_elapsed: float = Field(0.0, description="Time elapsed in seconds")
    optimality_gap: Optional[float] = Field(None, description="Optimality gap percentage")


class PortfolioSolution(BaseModel):
    """Portfolio solution."""
    status: SolutionStatus = Field(..., description="Solution status")
    objective_value: Optional[float] = Field(None, description="Objective value (risk)")
    weights: Optional[List[float]] = Field(None, description="Optimal portfolio weights")
    selection: Optional[List[int]] = Field(None, description="Selected assets (binary)")
    stats: Optional[SolverStats] = Field(None, description="Solver statistics")
    error: Optional[str] = Field(None, description="Error message if status is error")


class HeuristicSolution(BaseModel):
    """Heuristic solution."""
    method: str = Field(..., description="Heuristic method used")
    objective_value: float = Field(..., description="Objective value")
    weights: List[float] = Field(..., description="Portfolio weights")
    selection: Optional[List[int]] = Field(None, description="Selected assets")


class PortfolioOptimizationResponse(BaseModel):
    """Response model for portfolio optimization."""
    job_id: Optional[str] = Field(None, description="Job ID for async operations")
    solution: Optional[PortfolioSolution] = Field(None, description="Optimization solution")
    heuristic_solution: Optional[HeuristicSolution] = Field(None, description="Best heuristic solution")
    all_heuristic_solutions: Optional[List[Dict[str, float]]] = Field(
        None, 
        description="All heuristic solutions for comparison"
    )


class ErrorResponse(BaseModel):
    """Error response model."""
    error: bool = Field(True, description="Error flag")
    status_code: int = Field(..., description="HTTP status code")
    message: str = Field(..., description="Error message")
    details: Optional[Dict] = Field(None, description="Error details")


class JobStatus(BaseModel):
    """Job status for async operations."""
    job_id: str = Field(..., description="Job ID")
    status: str = Field(..., description="Job status: pending, processing, completed, failed")
    progress: Optional[float] = Field(None, description="Progress percentage (0-100)")
    message: Optional[str] = Field(None, description="Status message")



