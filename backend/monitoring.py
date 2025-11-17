"""
Monitoring and metrics collection for the application.
"""
import time
import psutil
import logging
from typing import Dict, Any
from datetime import datetime
from collections import defaultdict
from fastapi import Request
from contextlib import contextmanager

logger = logging.getLogger(__name__)


class MetricsCollector:
    """Collects application metrics."""
    
    def __init__(self):
        self.request_count = 0
        self.error_count = 0
        self.request_times: list = []
        self.endpoint_stats: Dict[str, Dict[str, Any]] = defaultdict(lambda: {
            'count': 0,
            'total_time': 0.0,
            'errors': 0
        })
        self.solver_stats: Dict[str, Any] = {
            'total_runs': 0,
            'successful': 0,
            'failed': 0,
            'avg_time': 0.0
        }
    
    def record_request(self, endpoint: str, duration: float, success: bool = True):
        """Record a request metric."""
        self.request_count += 1
        self.request_times.append(duration)
        
        # Keep only last 1000 requests
        if len(self.request_times) > 1000:
            self.request_times.pop(0)
        
        self.endpoint_stats[endpoint]['count'] += 1
        self.endpoint_stats[endpoint]['total_time'] += duration
        
        if not success:
            self.error_count += 1
            self.endpoint_stats[endpoint]['errors'] += 1
    
    def record_solver_run(self, duration: float, success: bool = True):
        """Record a solver run metric."""
        self.solver_stats['total_runs'] += 1
        
        if success:
            self.solver_stats['successful'] += 1
        else:
            self.solver_stats['failed'] += 1
        
        # Update average time
        total = self.solver_stats['total_runs']
        current_avg = self.solver_stats['avg_time']
        self.solver_stats['avg_time'] = (
            (current_avg * (total - 1) + duration) / total
        )
    
    def get_metrics(self) -> Dict[str, Any]:
        """Get all collected metrics."""
        avg_request_time = (
            sum(self.request_times) / len(self.request_times)
            if self.request_times else 0.0
        )
        
        # System metrics
        cpu_percent = psutil.cpu_percent(interval=0.1)
        memory = psutil.virtual_memory()
        
        return {
            'timestamp': datetime.utcnow().isoformat(),
            'requests': {
                'total': self.request_count,
                'errors': self.error_count,
                'avg_time_ms': avg_request_time * 1000,
                'endpoints': dict(self.endpoint_stats)
            },
            'solver': self.solver_stats,
            'system': {
                'cpu_percent': cpu_percent,
                'memory_percent': memory.percent,
                'memory_available_mb': memory.available / (1024 * 1024)
            }
        }


# Global metrics collector
metrics_collector = MetricsCollector()


@contextmanager
def track_request_time(endpoint: str):
    """Context manager to track request time."""
    start_time = time.time()
    success = True
    try:
        yield
    except Exception as e:
        success = False
        logger.error(f"Request to {endpoint} failed: {e}")
        raise
    finally:
        duration = time.time() - start_time
        metrics_collector.record_request(endpoint, duration, success)


async def monitoring_middleware(request: Request, call_next):
    """Middleware to track request metrics."""
    endpoint = f"{request.method} {request.url.path}"
    
    with track_request_time(endpoint):
        response = await call_next(request)
        return response

