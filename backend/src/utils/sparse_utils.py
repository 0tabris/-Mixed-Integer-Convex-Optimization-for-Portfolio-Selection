"""
Sparse matrix utilities for large-scale optimization.
"""
import numpy as np
from scipy import sparse
from scipy.sparse import csc_matrix, csr_matrix, spmatrix
from scipy.sparse.linalg import splu, spsolve
from typing import Union, Optional, Tuple
import warnings


class SparseMatrixUtils:
    """
    Utilities for sparse matrix operations.
    """
    
    @staticmethod
    def to_sparse(matrix: Union[np.ndarray, spmatrix],
                 format: str = 'csc') -> spmatrix:
        """
        Convert matrix to sparse format.
        
        Args:
            matrix: Dense or sparse matrix
            format: Sparse format ('csc', 'csr', 'coo')
            
        Returns:
            Sparse matrix
        """
        if sparse.issparse(matrix):
            if format == 'csc' and not isinstance(matrix, csc_matrix):
                return matrix.tocsc()
            elif format == 'csr' and not isinstance(matrix, csr_matrix):
                return matrix.tocsr()
            return matrix
        else:
            if format == 'csc':
                return csc_matrix(matrix)
            elif format == 'csr':
                return csr_matrix(matrix)
            else:
                return sparse.coo_matrix(matrix).tocsr()
    
    @staticmethod
    def sparse_cholesky(matrix: spmatrix, 
                       regularization: float = 1e-8) -> splu:
        """
        Compute sparse Cholesky factorization.
        
        Args:
            matrix: Sparse positive definite matrix
            regularization: Regularization parameter for numerical stability
            
        Returns:
            Sparse LU factorization object (for Cholesky-like structure)
        """
        # For sparse matrices, use LU factorization
        # Add regularization
        n = matrix.shape[0]
        regularized = matrix + regularization * sparse.eye(n, format=matrix.format)
        
        # Compute sparse LU factorization
        factor = splu(regularized)
        return factor
    
    @staticmethod
    def sparse_solve(factor: splu, b: np.ndarray) -> np.ndarray:
        """
        Solve sparse linear system using factorization.
        
        Args:
            factor: Sparse LU factorization
            b: Right-hand side vector
            
        Returns:
            Solution vector
        """
        return factor.solve(b)
    
    @staticmethod
    def sparse_matrix_vector_product(A: spmatrix, x: np.ndarray) -> np.ndarray:
        """
        Efficient sparse matrix-vector product.
        
        Args:
            A: Sparse matrix
            x: Vector
            
        Returns:
            A @ x
        """
        return A.dot(x)
    
    @staticmethod
    def sparse_quadratic_form(A: spmatrix, x: np.ndarray) -> float:
        """
        Compute quadratic form x^T A x efficiently.
        
        Args:
            A: Sparse matrix
            x: Vector
            
        Returns:
            x^T A x
        """
        return float(x.T @ A @ x)
    
    @staticmethod
    def estimate_sparsity(matrix: Union[np.ndarray, spmatrix]) -> float:
        """
        Estimate sparsity of matrix.
        
        Args:
            matrix: Matrix to analyze
            
        Returns:
            Sparsity ratio (0 = dense, 1 = completely sparse)
        """
        if sparse.issparse(matrix):
            n_elements = matrix.shape[0] * matrix.shape[1]
            n_nonzero = matrix.nnz
            return 1.0 - (n_nonzero / n_elements)
        else:
            n_elements = matrix.size
            n_nonzero = np.count_nonzero(matrix)
            return 1.0 - (n_nonzero / n_elements)
    
    @staticmethod
    def should_use_sparse(matrix: Union[np.ndarray, spmatrix],
                         threshold: float = 0.5) -> bool:
        """
        Determine if sparse representation should be used.
        
        Args:
            matrix: Matrix to analyze
            threshold: Sparsity threshold (use sparse if sparsity > threshold)
            
        Returns:
            True if sparse should be used
        """
        sparsity = SparseMatrixUtils.estimate_sparsity(matrix)
        return sparsity > threshold


class FactorModelSparse:
    """
    Efficient sparse operations for factor models.
    """
    
    @staticmethod
    def factor_model_to_sparse(F: np.ndarray, D: np.ndarray) -> spmatrix:
        """
        Convert factor model to sparse covariance representation.
        
        Factor model: Σ = F·Fᵀ + D
        
        Args:
            F: Factor loading matrix (n x k)
            D: Diagonal matrix (n,)
            
        Returns:
            Sparse covariance matrix
        """
        n, k = F.shape
        
        # F @ F^T is typically dense, but we can keep it sparse if F is sparse
        F_sparse = sparse.csc_matrix(F)
        FFt = F_sparse @ F_sparse.T
        
        # D is diagonal, so it's sparse
        D_sparse = sparse.diags(D, format='csc')
        
        # Sum (may be dense, but we try to keep it sparse)
        Sigma = FFt + D_sparse
        
        return Sigma
    
    @staticmethod
    def efficient_matrix_vector_product(F: np.ndarray, D: np.ndarray,
                                       w: np.ndarray) -> np.ndarray:
        """
        Efficient matrix-vector product: Σ·w = F·(Fᵀ·w) + D·w
        
        Avoids forming full n×n matrix.
        
        Args:
            F: Factor loading matrix (n x k)
            D: Diagonal matrix (n,)
            w: Vector (n,)
            
        Returns:
            Σ @ w
        """
        # Compute F^T @ w (k x 1)
        Ft_w = F.T @ w
        
        # Compute F @ (F^T @ w) (n x 1)
        F_Ft_w = F @ Ft_w
        
        # Add diagonal: D @ w
        D_w = D * w
        
        return F_Ft_w + D_w
    
    @staticmethod
    def efficient_quadratic_form(F: np.ndarray, D: np.ndarray,
                                 w: np.ndarray) -> float:
        """
        Efficient quadratic form: w^T Σ w = w^T (F·Fᵀ + D) w
        
        Args:
            F: Factor loading matrix (n x k)
            D: Diagonal matrix (n,)
            w: Vector (n,)
            
        Returns:
            w^T Σ w
        """
        # w^T F F^T w = (F^T w)^T (F^T w) = ||F^T w||^2
        Ft_w = F.T @ w
        FFt_term = np.sum(Ft_w ** 2)
        
        # w^T D w = sum(w_i^2 * D_i)
        D_term = np.sum(w ** 2 * D)
        
        return float(FFt_term + D_term)
    
    @staticmethod
    def woodbury_update(F: np.ndarray, D: np.ndarray,
                       U: np.ndarray, V: np.ndarray,
                       C: Optional[np.ndarray] = None) -> Tuple[np.ndarray, np.ndarray]:
        """
        Woodbury matrix identity for factor model updates.
        
        (F F^T + D + U C V^T)^(-1) can be computed efficiently.
        
        Args:
            F: Factor loading matrix (n x k)
            D: Diagonal matrix (n,)
            U: Update matrix (n x m)
            V: Update matrix (n x m)
            C: Update matrix (m x m), defaults to identity
            
        Returns:
            Updated factor model (F_new, D_new)
        """
        # Simplified version: for rank-1 updates
        # Full Woodbury implementation would be more complex
        
        if C is None:
            C = np.eye(U.shape[1])
        
        # For now, return original (full implementation would update F and D)
        # This is a placeholder for the Woodbury update logic
        warnings.warn("Woodbury update not fully implemented, returning original")
        return F, D



