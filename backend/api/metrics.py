"""
Metrics API endpoint.
"""
from fastapi import APIRouter
from monitoring import metrics_collector

router = APIRouter(prefix="/api/metrics", tags=["metrics"])


@router.get("/")
async def get_metrics():
    """Get application metrics."""
    return metrics_collector.get_metrics()


@router.get("/health")
async def detailed_health():
    """Detailed health check with metrics."""
    metrics = metrics_collector.get_metrics()
    
    # Determine health status
    is_healthy = (
        metrics['system']['cpu_percent'] < 90 and
        metrics['system']['memory_percent'] < 90
    )
    
    return {
        "status": "healthy" if is_healthy else "degraded",
        "metrics": metrics
    }

