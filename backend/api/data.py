"""
Market data API endpoints.
"""
import sys
import os
from fastapi import APIRouter, HTTPException, Query
from typing import List, Optional, Dict
import logging
import numpy as np
import pandas as pd

# Add project root to path
project_root = os.path.dirname(os.path.dirname(os.path.dirname(__file__)))
if project_root not in sys.path:
    sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.dirname(__file__))))

logger = logging.getLogger(__name__)

router = APIRouter(prefix="/api/data", tags=["data"])


@router.get("/assets")
async def get_assets(
    universe: Optional[str] = Query(None, description="Asset universe (e.g., 'SP500', 'R2000')"),
    limit: int = Query(100, description="Maximum number of assets to return")
):
    """
    Get list of available assets.
    
    Returns asset identifiers and metadata.
    """
    try:
        # Placeholder: In production, fetch from database or data source
        # For now, return sample data
        assets = [
            {
                "id": i,
                "ticker": f"ASSET_{i:03d}",
                "name": f"Asset {i}",
                "sector": "Technology" if i % 3 == 0 else "Finance" if i % 3 == 1 else "Healthcare"
            }
            for i in range(min(limit, 100))
        ]
        
        return {
            "assets": assets,
            "count": len(assets),
            "universe": universe or "default"
        }
    except Exception as e:
        logger.error(f"Error fetching assets: {str(e)}", exc_info=True)
        raise HTTPException(status_code=500, detail=str(e))


@router.get("/returns")
async def get_returns(
    assets: List[str] = Query(..., description="List of asset identifiers"),
    start_date: Optional[str] = Query(None, description="Start date (YYYY-MM-DD)"),
    end_date: Optional[str] = Query(None, description="End date (YYYY-MM-DD)"),
    frequency: str = Query("daily", description="Frequency: daily, weekly, monthly")
):
    """
    Get historical returns for assets.
    
    Returns time series of returns.
    """
    try:
        # Placeholder: In production, fetch from data source
        # For now, return sample data
        n_assets = len(assets)
        n_periods = 252  # Daily for 1 year
        
        # Generate sample returns
        returns_data = np.random.randn(n_periods, n_assets) * 0.02  # 2% daily volatility
        
        dates = pd.date_range(end=pd.Timestamp.today(), periods=n_periods, freq='D')
        
        returns = {
            "dates": [d.isoformat() for d in dates],
            "returns": returns_data.tolist(),
            "assets": assets,
            "frequency": frequency
        }
        
        return returns
    except Exception as e:
        logger.error(f"Error fetching returns: {str(e)}", exc_info=True)
        raise HTTPException(status_code=500, detail=str(e))


@router.get("/covariance")
async def get_covariance(
    assets: List[str] = Query(..., description="List of asset identifiers"),
    method: str = Query("sample", description="Estimation method: sample, shrinkage, factor"),
    lookback: int = Query(252, description="Lookback period in days")
):
    """
    Get covariance matrix for assets.
    
    Returns covariance matrix and metadata.
    """
    try:
        n_assets = len(assets)
        
        # Placeholder: In production, estimate from historical data
        # For now, generate sample covariance matrix
        # Create positive definite matrix
        A = np.random.randn(n_assets, n_assets)
        covariance = A @ A.T / n_assets + np.eye(n_assets) * 0.01
        
        return {
            "covariance": covariance.tolist(),
            "assets": assets,
            "method": method,
            "lookback": lookback,
            "type": "full"
        }
    except Exception as e:
        logger.error(f"Error computing covariance: {str(e)}", exc_info=True)
        raise HTTPException(status_code=500, detail=str(e))


@router.get("/factor-model")
async def get_factor_model(
    assets: List[str] = Query(..., description="List of asset identifiers"),
    n_factors: int = Query(5, description="Number of factors"),
    lookback: int = Query(252, description="Lookback period in days")
):
    """
    Get factor model for assets.
    
    Returns factor loading matrix and diagonal.
    """
    try:
        n_assets = len(assets)
        
        # Placeholder: In production, estimate from historical data
        # For now, generate sample factor model
        factor = np.random.randn(n_assets, n_factors) * 0.1
        diagonal = np.random.rand(n_assets) * 0.01 + 0.01
        
        return {
            "factor": factor.tolist(),
            "diagonal": diagonal.tolist(),
            "assets": assets,
            "n_factors": n_factors,
            "lookback": lookback,
            "type": "factor"
        }
    except Exception as e:
        logger.error(f"Error computing factor model: {str(e)}", exc_info=True)
        raise HTTPException(status_code=500, detail=str(e))


@router.get("/expected-returns")
async def get_expected_returns(
    assets: List[str] = Query(..., description="List of asset identifiers"),
    method: str = Query("historical", description="Estimation method: historical, capm, black-litterman"),
    lookback: int = Query(252, description="Lookback period in days")
):
    """
    Get expected returns for assets.
    
    Returns expected returns vector.
    """
    try:
        n_assets = len(assets)
        
        # Placeholder: In production, estimate from data
        # For now, generate sample expected returns
        expected_returns = np.random.rand(n_assets) * 0.1 + 0.05  # 5-15% annual
        
        return {
            "expected_returns": expected_returns.tolist(),
            "assets": assets,
            "method": method,
            "lookback": lookback
        }
    except Exception as e:
        logger.error(f"Error computing expected returns: {str(e)}", exc_info=True)
        raise HTTPException(status_code=500, detail=str(e))



