"""
Factorization caching for efficient large-scale optimization.
"""
import numpy as np
from scipy.linalg import cholesky
from scipy import sparse
from scipy.sparse.linalg import splu
from typing import Dict, Optional, Tuple, Any
import hashlib
import pickle
from collections import OrderedDict
import time


class CholeskyCache:
    """
    Cache for Cholesky factorizations with LRU eviction.
    """
    
    def __init__(self, max_size: int = 100, use_sparse: bool = False):
        """
        Initialize Cholesky cache.
        
        Args:
            max_size: Maximum number of cached factorizations
            use_sparse: Whether to use sparse factorizations
        """
        self.max_size = max_size
        self.use_sparse = use_sparse
        self.cache: OrderedDict[str, Dict[str, Any]] = OrderedDict()
        self.hits = 0
        self.misses = 0
    
    def _compute_hash(self, matrix: np.ndarray, 
                     regularization: float = 0.0) -> str:
        """
        Compute hash key for matrix.
        
        Args:
            matrix: Matrix to hash
            regularization: Regularization parameter
            
        Returns:
            Hash string
        """
        # Use matrix data and shape for hashing
        if hasattr(matrix, 'data'):
            # Sparse matrix
            data = matrix.data
            indices = matrix.indices
            indptr = matrix.indptr
            shape = matrix.shape
            key_data = f"{data.tobytes()}{indices.tobytes()}{indptr.tobytes()}{shape}{regularization}"
        else:
            # Dense matrix
            key_data = f"{matrix.tobytes()}{matrix.shape}{regularization}"
        
        return hashlib.md5(key_data.encode() if isinstance(key_data, str) else key_data).hexdigest()
    
    def get(self, matrix: np.ndarray,
           regularization: float = 1e-8) -> Optional[Any]:
        """
        Get cached Cholesky factorization.
        
        Args:
            matrix: Matrix to factorize
            regularization: Regularization parameter
            
        Returns:
            Cached factorization or None
        """
        key = self._compute_hash(matrix, regularization)
        
        if key in self.cache:
            # Move to end (most recently used)
            self.cache.move_to_end(key)
            self.hits += 1
            return self.cache[key]['factor']
        else:
            self.misses += 1
            return None
    
    def put(self, matrix: np.ndarray, factor: Any,
           regularization: float = 1e-8,
           metadata: Optional[Dict] = None):
        """
        Store Cholesky factorization in cache.
        
        Args:
            matrix: Matrix that was factorized
            factor: Factorization result
            regularization: Regularization parameter used
            metadata: Optional metadata (e.g., computation time)
        """
        key = self._compute_hash(matrix, regularization)
        
        # Remove if exists
        if key in self.cache:
            self.cache.pop(key)
        
        # Add new entry
        self.cache[key] = {
            'factor': factor,
            'regularization': regularization,
            'timestamp': time.time(),
            'metadata': metadata or {}
        }
        
        # Evict if over size limit
        if len(self.cache) > self.max_size:
            # Remove least recently used (first item)
            self.cache.popitem(last=False)
    
    def invalidate(self, matrix: np.ndarray,
                  regularization: float = 1e-8):
        """
        Invalidate cache entry for matrix.
        
        Args:
            matrix: Matrix to invalidate
            regularization: Regularization parameter
        """
        key = self._compute_hash(matrix, regularization)
        if key in self.cache:
            self.cache.pop(key)
    
    def clear(self):
        """Clear all cache entries."""
        self.cache.clear()
        self.hits = 0
        self.misses = 0
    
    def get_stats(self) -> Dict[str, Any]:
        """
        Get cache statistics.
        
        Returns:
            Dictionary with cache statistics
        """
        total = self.hits + self.misses
        hit_rate = self.hits / total if total > 0 else 0.0
        
        return {
            'size': len(self.cache),
            'max_size': self.max_size,
            'hits': self.hits,
            'misses': self.misses,
            'hit_rate': hit_rate
        }


class FactorizationCache:
    """
    Manages factorization caching with rank-1 updates.
    """
    
    def __init__(self, max_size: int = 100, use_sparse: bool = False):
        """
        Initialize factorization cache.
        
        Args:
            max_size: Maximum cache size
            use_sparse: Whether to use sparse factorizations
        """
        self.cholesky_cache = CholeskyCache(max_size, use_sparse)
        self.use_sparse = use_sparse
    
    def get_cholesky(self, matrix: np.ndarray,
                    regularization: float = 1e-8,
                    force_recompute: bool = False) -> Tuple[Any, bool]:
        """
        Get Cholesky factorization (cached or computed).
        
        Args:
            matrix: Matrix to factorize
            regularization: Regularization parameter
            force_recompute: Force recomputation even if cached
            
        Returns:
            Tuple of (factorization, was_cached)
        """
        if not force_recompute:
            cached = self.cholesky_cache.get(matrix, regularization)
            if cached is not None:
                return cached, True
        
        # Compute factorization
        if self.use_sparse:
            from scipy.sparse.linalg import splu
            from scipy.sparse import csc_matrix
            n = matrix.shape[0]
            regularized = matrix + regularization * sparse.eye(n)
            if not sparse.issparse(regularized):
                regularized = csc_matrix(regularized)
            factor = splu(regularized)
        else:
            regularized = matrix + regularization * np.eye(matrix.shape[0])
            factor = cholesky(regularized, lower=True)
        
        # Cache it
        self.cholesky_cache.put(matrix, factor, regularization)
        
        return factor, False
    
    def rank1_update(self, base_matrix: np.ndarray,
                   base_factor: Any,
                   u: np.ndarray, v: np.ndarray,
                   alpha: float = 1.0) -> Any:
        """
        Rank-1 update to Cholesky factorization.
        
        Updates factorization for: A + alpha * u @ v^T
        
        Args:
            base_matrix: Original matrix
            base_factor: Original factorization
            u: Update vector
            v: Update vector
            alpha: Update coefficient
            
        Returns:
            Updated factorization
        """
        # For rank-1 updates, we can use Sherman-Morrison formula
        # But for Cholesky, we typically recompute or use specialized algorithms
        # For now, we'll recompute (can be optimized later)
        
        updated_matrix = base_matrix + alpha * np.outer(u, v)
        factor, _ = self.get_cholesky(updated_matrix, force_recompute=True)
        
        return factor
    
    def clear(self):
        """Clear all caches."""
        self.cholesky_cache.clear()
    
    def get_stats(self) -> Dict[str, Any]:
        """
        Get cache statistics.
        
        Returns:
            Dictionary with statistics
        """
        return {
            'cholesky': self.cholesky_cache.get_stats()
        }


class FactorModelCache:
    """
    Specialized cache for factor model operations.
    """
    
    def __init__(self, max_size: int = 50):
        """
        Initialize factor model cache.
        
        Args:
            max_size: Maximum cache size
        """
        self.max_size = max_size
        self.cache: OrderedDict[str, Dict[str, Any]] = OrderedDict()
    
    def _compute_hash(self, F: np.ndarray, D: np.ndarray) -> str:
        """Compute hash for factor model."""
        key_data = f"{F.tobytes()}{D.tobytes()}{F.shape}{D.shape}"
        return hashlib.md5(key_data).hexdigest()
    
    def get_factorization(self, F: np.ndarray, D: np.ndarray) -> Optional[Any]:
        """Get cached factorization for factor model."""
        key = self._compute_hash(F, D)
        if key in self.cache:
            self.cache.move_to_end(key)
            return self.cache[key]['factor']
        return None
    
    def put_factorization(self, F: np.ndarray, D: np.ndarray, factor: Any):
        """Cache factorization for factor model."""
        key = self._compute_hash(F, D)
        
        if key in self.cache:
            self.cache.pop(key)
        
        self.cache[key] = {'factor': factor}
        
        if len(self.cache) > self.max_size:
            self.cache.popitem(last=False)
    
    def clear(self):
        """Clear cache."""
        self.cache.clear()

