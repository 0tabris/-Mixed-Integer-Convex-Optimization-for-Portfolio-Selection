"""
Tests for utilities.
"""
import sys
import os
import numpy as np
import pytest

# Add project root to path
project_root = os.path.dirname(os.path.dirname(os.path.dirname(__file__)))
if project_root not in sys.path:
    sys.path.insert(0, project_root)

from backend.src.utils.sparse_utils import SparseMatrixUtils
from backend.src.utils.memory import MemoryMonitor
from backend.src.utils.profiling import PerformanceProfiler


class TestSparseUtils:
    """Test sparse matrix utilities."""
    
    def test_sparse_matrix_creation(self):
        """Test creating sparse matrix."""
        n = 10
        dense = np.random.randn(n, n)
        dense = dense @ dense.T  # Make positive definite
        
        sparse = SparseMatrixUtils.to_sparse(dense)
        
        assert sparse.shape == (n, n)
    
    def test_sparse_matrix_vector_product(self):
        """Test sparse matrix-vector product."""
        n = 10
        dense = np.random.randn(n, n)
        dense = dense @ dense.T
        
        sparse = SparseMatrixUtils.to_sparse(dense)
        vector = np.random.randn(n)
        
        result_sparse = SparseMatrixUtils.matvec(sparse, vector)
        result_dense = dense @ vector
        
        assert np.allclose(result_sparse, result_dense)


class TestMemoryMonitor:
    """Test memory monitoring."""
    
    def test_memory_monitor_initialization(self):
        """Test memory monitor initialization."""
        monitor = MemoryMonitor()
        
        assert monitor is not None
    
    def test_memory_usage_tracking(self):
        """Test memory usage tracking."""
        monitor = MemoryMonitor()
        
        usage = monitor.get_memory_usage()
        
        assert 'rss_mb' in usage
        assert 'vms_mb' in usage
        assert usage['rss_mb'] > 0


class TestPerformanceProfiler:
    """Test performance profiling."""
    
    def test_profiler_initialization(self):
        """Test profiler initialization."""
        profiler = PerformanceProfiler()
        
        assert profiler is not None
    
    def test_timing(self):
        """Test timing functionality."""
        profiler = PerformanceProfiler()
        
        with profiler.timer('test_operation'):
            # Simulate some work
            _ = np.random.randn(100, 100)
        
        timings = profiler.get_timings()
        
        assert 'test_operation' in timings
        assert timings['test_operation'] > 0



