"""
Backtesting API endpoints.
"""
import sys
import os
from fastapi import APIRouter, HTTPException, BackgroundTasks
from typing import Dict, List, Optional
from pydantic import BaseModel
import logging
import uuid
import numpy as np
import pandas as pd

# Add project root to path
project_root = os.path.dirname(os.path.dirname(os.path.dirname(__file__)))
if project_root not in sys.path:
    sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.dirname(__file__))))

from backend.backtests.engine import BacktestEngine
from backend.backtests.metrics import PerformanceMetrics
from backend.backtests.stability import PortfolioStability

logger = logging.getLogger(__name__)

router = APIRouter(prefix="/api/backtest", tags=["backtest"])

# In-memory backtest storage
backtest_storage: Dict[str, Dict] = {}


class BacktestRequest(BaseModel):
    """Backtest request model."""
    symbols: List[str]
    start_date: str
    end_date: str
    in_sample_days: int = 252
    out_of_sample_days: int = 63
    rebalance_frequency: str = 'monthly'
    constraints: Optional[Dict] = None
    benchmark_symbol: Optional[str] = None
    solver_options: Optional[Dict] = None


def run_backtest_task(backtest_id: str, request: BacktestRequest):
    """Background task to run backtest."""
    try:
        engine = BacktestEngine(solver_options=request.solver_options)
        result = engine.run_backtest(
            symbols=request.symbols,
            start_date=request.start_date,
            end_date=request.end_date,
            in_sample_days=request.in_sample_days,
            out_of_sample_days=request.out_of_sample_days,
            rebalance_frequency=request.rebalance_frequency,
            constraints=request.constraints,
            benchmark_symbol=request.benchmark_symbol
        )
        
        # Compute metrics
        metrics = PerformanceMetrics.compute_all_metrics(result)
        
        # Compute stability metrics
        stability = PortfolioStability.compute_all_stability_metrics(
            result,
            benchmark_returns=result.get('benchmark_returns')
        )
        
        # Convert to JSON-serializable format
        def convert_to_dict(obj):
            if isinstance(obj, pd.Series):
                return {
                    'values': obj.values.tolist(),
                    'index': obj.index.tolist()
                }
            elif isinstance(obj, pd.DataFrame):
                return obj.to_dict()
            elif isinstance(obj, np.ndarray):
                return obj.tolist()
            elif isinstance(obj, (np.integer, np.floating)):
                return obj.item()
            elif isinstance(obj, dict):
                return {k: convert_to_dict(v) for k, v in obj.items()}
            elif isinstance(obj, list):
                return [convert_to_dict(item) for item in obj]
            else:
                return obj
        
        result_dict = convert_to_dict(result)
        
        backtest_storage[backtest_id].update({
            'status': 'completed',
            'result': result_dict,
            'metrics': convert_to_dict(metrics),
            'stability': convert_to_dict(stability)
        })
        
    except Exception as e:
        logger.error(f"Error in backtest task: {str(e)}", exc_info=True)
        backtest_storage[backtest_id].update({
            'status': 'error',
            'error': str(e)
        })


@router.post("/run")
async def run_backtest(
    request: BacktestRequest,
    background_tasks: BackgroundTasks
):
    """
    Run backtest.
    
    Returns backtest ID for tracking.
    """
    try:
        backtest_id = str(uuid.uuid4())
        
        # Store backtest
        backtest_storage[backtest_id] = {
            'status': 'running',
            'request': request.model_dump()
        }
        
        # Run backtest in background
        background_tasks.add_task(run_backtest_task, backtest_id, request)
        
        return {
            "backtest_id": backtest_id,
            "status": "running",
            "message": "Backtest started. Use GET /api/backtest/results/{backtest_id} to get results."
        }
    except Exception as e:
        logger.error(f"Error starting backtest: {str(e)}", exc_info=True)
        raise HTTPException(status_code=500, detail=str(e))


@router.get("/results/{backtest_id}")
async def get_backtest_results(backtest_id: str):
    """
    Get backtest results.
    
    Returns backtest results with metrics.
    """
    if backtest_id not in backtest_storage:
        raise HTTPException(status_code=404, detail="Backtest not found")
    
    backtest = backtest_storage[backtest_id]
    
    if backtest['status'] == 'running':
        return {
            "backtest_id": backtest_id,
            "status": "running",
            "message": "Backtest still running. Please check again later."
        }
    
    if backtest['status'] == 'error':
        return {
            "backtest_id": backtest_id,
            "status": "error",
            "error": backtest.get('error', 'Unknown error')
        }
    
    return {
        "backtest_id": backtest_id,
        "status": backtest['status'],
        "result": backtest.get('result'),
        "metrics": backtest.get('metrics'),
        "stability": backtest.get('stability')
    }


@router.get("/metrics/{backtest_id}")
async def get_backtest_metrics(backtest_id: str):
    """
    Get backtest performance metrics.
    
    Returns performance metrics only.
    """
    if backtest_id not in backtest_storage:
        raise HTTPException(status_code=404, detail="Backtest not found")
    
    backtest = backtest_storage[backtest_id]
    
    if backtest['status'] != 'completed':
        raise HTTPException(status_code=400, detail="Backtest not completed")
    
    return {
        "backtest_id": backtest_id,
        "metrics": backtest.get('metrics'),
        "stability": backtest.get('stability')
    }


@router.get("/results")
async def list_backtests():
    """List all backtests."""
    return {
        "backtests": [
            {
                "backtest_id": bid,
                "status": b['status'],
                "symbols": b.get('request', {}).get('symbols', []),
                "start_date": b.get('request', {}).get('start_date'),
                "end_date": b.get('request', {}).get('end_date')
            }
            for bid, b in backtest_storage.items()
        ]
    }



