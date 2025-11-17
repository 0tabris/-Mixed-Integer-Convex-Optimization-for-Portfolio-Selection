"""
Performance profiling utilities.
"""
import time
import cProfile
import pstats
import io
from functools import wraps
from typing import Dict, List, Optional, Callable, Any
import numpy as np
from collections import defaultdict


class PerformanceProfiler:
    """
    Performance profiling for optimization code.
    """
    
    def __init__(self):
        """Initialize profiler."""
        self.timings: Dict[str, List[float]] = defaultdict(list)
        self.counts: Dict[str, int] = defaultdict(int)
        self.profiler = cProfile.Profile()
        self.is_profiling = False
    
    def time_function(self, func_name: str):
        """
        Decorator to time function execution.
        
        Args:
            func_name: Name for the function in profiling
        """
        def decorator(func: Callable) -> Callable:
            @wraps(func)
            def wrapper(*args, **kwargs):
                start = time.perf_counter()
                result = func(*args, **kwargs)
                elapsed = time.perf_counter() - start
                
                self.timings[func_name].append(elapsed)
                self.counts[func_name] += 1
                
                return result
            return wrapper
        return decorator
    
    def start_profiling(self):
        """Start cProfile profiling."""
        self.profiler.enable()
        self.is_profiling = True
    
    def stop_profiling(self):
        """Stop cProfile profiling."""
        self.profiler.disable()
        self.is_profiling = False
    
    def get_profile_stats(self, sort_by: str = 'cumulative',
                         top_n: int = 20) -> str:
        """
        Get profiling statistics.
        
        Args:
            sort_by: Sort key ('cumulative', 'time', 'calls')
            top_n: Number of top functions to show
            
        Returns:
            Formatted statistics string
        """
        s = io.StringIO()
        stats = pstats.Stats(self.profiler, stream=s)
        stats.sort_stats(sort_by)
        stats.print_stats(top_n)
        return s.getvalue()
    
    def get_timing_stats(self) -> Dict[str, Dict[str, float]]:
        """
        Get timing statistics.
        
        Returns:
            Dictionary with timing statistics per function
        """
        stats = {}
        for func_name, times in self.timings.items():
            if times:
                stats[func_name] = {
                    'mean': float(np.mean(times)),
                    'std': float(np.std(times)),
                    'min': float(np.min(times)),
                    'max': float(np.max(times)),
                    'total': float(np.sum(times)),
                    'count': self.counts[func_name]
                }
        return stats
    
    def get_hot_paths(self, threshold: float = 0.1) -> List[tuple]:
        """
        Identify hot paths (functions taking > threshold of total time).
        
        Args:
            threshold: Time threshold (fraction of total)
            
        Returns:
            List of (function_name, time_fraction) tuples
        """
        total_time = sum([np.sum(times) for times in self.timings.values()])
        
        if total_time == 0:
            return []
        
        hot_paths = []
        for func_name, times in self.timings.items():
            func_total = np.sum(times)
            fraction = func_total / total_time
            if fraction > threshold:
                hot_paths.append((func_name, fraction))
        
        # Sort by fraction (descending)
        hot_paths.sort(key=lambda x: x[1], reverse=True)
        return hot_paths
    
    def reset(self):
        """Reset all profiling data."""
        self.timings.clear()
        self.counts.clear()
        self.profiler = cProfile.Profile()
        self.is_profiling = False
    
    def print_summary(self):
        """Print profiling summary."""
        print("=== Performance Profiling Summary ===")
        print()
        
        timing_stats = self.get_timing_stats()
        if timing_stats:
            print("Timing Statistics:")
            for func_name, stats in sorted(timing_stats.items(), 
                                         key=lambda x: x[1]['total'], 
                                         reverse=True):
                print(f"  {func_name}:")
                print(f"    Mean: {stats['mean']:.4f}s")
                print(f"    Total: {stats['total']:.4f}s")
                print(f"    Calls: {stats['count']}")
            print()
        
        hot_paths = self.get_hot_paths()
        if hot_paths:
            print("Hot Paths (>10% of total time):")
            for func_name, fraction in hot_paths:
                print(f"  {func_name}: {fraction*100:.1f}%")
            print()


class MetricsCollector:
    """
    Collects performance metrics during optimization.
    """
    
    def __init__(self):
        """Initialize metrics collector."""
        self.metrics: Dict[str, List[Any]] = defaultdict(list)
    
    def record(self, metric_name: str, value: Any):
        """
        Record a metric value.
        
        Args:
            metric_name: Name of metric
            value: Metric value
        """
        self.metrics[metric_name].append(value)
    
    def get_metric(self, metric_name: str) -> List[Any]:
        """
        Get all values for a metric.
        
        Args:
            metric_name: Name of metric
            
        Returns:
            List of metric values
        """
        return self.metrics[metric_name].copy()
    
    def get_summary(self) -> Dict[str, Dict[str, Any]]:
        """
        Get summary statistics for all metrics.
        
        Returns:
            Dictionary with metric summaries
        """
        summary = {}
        for metric_name, values in self.metrics.items():
            if values and isinstance(values[0], (int, float)):
                summary[metric_name] = {
                    'mean': float(np.mean(values)),
                    'std': float(np.std(values)),
                    'min': float(np.min(values)),
                    'max': float(np.max(values)),
                    'count': len(values)
                }
            else:
                summary[metric_name] = {
                    'count': len(values),
                    'last': values[-1] if values else None
                }
        return summary
    
    def clear(self):
        """Clear all metrics."""
        self.metrics.clear()



