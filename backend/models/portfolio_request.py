"""
Pydantic models for portfolio optimization requests.
"""
from pydantic import BaseModel, Field, validator
from typing import List, Optional, Dict, Union
import numpy as np


class RiskModel(BaseModel):
    """Risk model specification."""
    type: str = Field(..., description="Risk model type: 'covariance' or 'factor'")
    covariance: Optional[List[List[float]]] = Field(None, description="Full covariance matrix (n×n)")
    factor: Optional[List[List[float]]] = Field(None, description="Factor loading matrix (n×k)")
    diagonal: Optional[List[float]] = Field(None, description="Diagonal matrix for factor model (n,)")
    
    @validator('type')
    def validate_type(cls, v):
        if v not in ['covariance', 'factor']:
            raise ValueError("type must be 'covariance' or 'factor'")
        return v
    
    @validator('factor', 'diagonal')
    def validate_factor_model(cls, v, values):
        if values.get('type') == 'factor':
            if v is None:
                raise ValueError("factor and diagonal are required for factor model")
        return v
    
    @validator('covariance')
    def validate_covariance(cls, v, values):
        if values.get('type') == 'covariance':
            if v is None:
                raise ValueError("covariance is required for covariance model")
        return v


class TransactionCostsConfig(BaseModel):
    """Transaction costs configuration."""
    fixed: Optional[Union[float, List[float]]] = Field(None, description="Fixed cost per asset")
    proportional: Optional[Union[float, List[float]]] = Field(None, description="Proportional cost per unit traded")
    initial_weights: Optional[List[float]] = Field(None, description="Initial portfolio weights")


class SectorConfig(BaseModel):
    """Sector constraints configuration."""
    mapping: Dict[str, List[int]] = Field(..., description="Sector name to asset indices mapping")
    caps: Optional[Dict[str, float]] = Field(None, description="Maximum weight per sector")
    floors: Optional[Dict[str, float]] = Field(None, description="Minimum weight per sector")


class RegulatoryConfig(BaseModel):
    """Regulatory constraints configuration."""
    max_weight: Optional[float] = Field(None, description="Maximum weight per asset")
    long_only: bool = Field(True, description="Long-only constraint")
    leverage_limit: Optional[float] = Field(None, description="Maximum leverage")
    esg_scores: Optional[List[float]] = Field(None, description="ESG scores for each asset")
    esg_threshold: Optional[float] = Field(None, description="Minimum ESG score threshold")


class ConstraintsConfig(BaseModel):
    """Constraints configuration."""
    cardinality: Optional[int] = Field(None, description="Maximum number of assets")
    return_target: Optional[float] = Field(None, description="Minimum expected return target")
    big_m: float = Field(1.0, description="Big M constant for linking constraints")
    cost_multiplier: float = Field(0.0, description="Multiplier for transaction costs in objective")
    transaction_costs: Optional[TransactionCostsConfig] = None
    sector: Optional[SectorConfig] = None
    regulatory: Optional[RegulatoryConfig] = None


class PortfolioOptimizationRequest(BaseModel):
    """Request model for portfolio optimization."""
    expected_returns: List[float] = Field(..., description="Expected returns for each asset")
    risk_model: RiskModel = Field(..., description="Risk model specification")
    constraints: ConstraintsConfig = Field(..., description="Constraints configuration")
    solver_options: Optional[Dict[str, Union[str, int, float, bool]]] = Field(
        None, 
        description="Solver configuration options"
    )
    use_heuristics: bool = Field(True, description="Whether to use heuristics for initial solution")
    
    @validator('expected_returns')
    def validate_returns(cls, v):
        if len(v) == 0:
            raise ValueError("expected_returns cannot be empty")
        if any(not isinstance(r, (int, float)) for r in v):
            raise ValueError("expected_returns must contain numbers")
        return v


class SolverOptions(BaseModel):
    """Solver options."""
    branching_rule: str = Field('most_fractional', description="Branching rule")
    node_selection: str = Field('best_bound', description="Node selection strategy")
    time_limit: int = Field(3600, description="Time limit in seconds")
    node_limit: int = Field(10000, description="Maximum number of nodes")
    use_sparse: bool = Field(True, description="Use sparse matrices")
    optimality_tolerance: float = Field(1e-6, description="Optimality tolerance")



