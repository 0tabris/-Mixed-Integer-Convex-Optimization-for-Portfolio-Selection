"""
Quadratic subproblem solver for continuous relaxations.
"""
import numpy as np
from scipy.linalg import cholesky, solve_triangular
from scipy.sparse import csc_matrix
from scipy.sparse.linalg import spsolve
from typing import Dict, Optional, Tuple
import cvxpy as cp
from functools import lru_cache


class QPSubproblemSolver:
    """
    Solves quadratic programming subproblems in branch-and-bound.
    """
    
    def __init__(self, covariance: np.ndarray, use_sparse: bool = False):
        """
        Initialize QP solver.
        
        Args:
            covariance: Covariance matrix (n x n)
            use_sparse: Whether to use sparse matrix operations
        """
        self.covariance = covariance
        self.use_sparse = use_sparse
        self.cholesky_cache = {}
        self.factorization_cache = {}
        
        if use_sparse:
            self.covariance = csc_matrix(covariance)
    
    def compute_cholesky(self, matrix: np.ndarray, 
                        cache_key: Optional[str] = None) -> np.ndarray:
        """
        Compute Cholesky factorization with caching.
        
        Args:
            matrix: Positive definite matrix
            cache_key: Optional cache key for reuse
            
        Returns:
            Lower triangular Cholesky factor
        """
        if cache_key and cache_key in self.cholesky_cache:
            return self.cholesky_cache[cache_key]
        
        try:
            # Add small regularization for numerical stability
            regularized = matrix + np.eye(matrix.shape[0]) * 1e-8
            L = cholesky(regularized, lower=True)
            
            if cache_key:
                self.cholesky_cache[cache_key] = L
            
            return L
        except np.linalg.LinAlgError:
            # If Cholesky fails, use regularized version
            regularized = matrix + np.eye(matrix.shape[0]) * 1e-6
            L = cholesky(regularized, lower=True)
            
            if cache_key:
                self.cholesky_cache[cache_key] = L
            
            return L
    
    def update_cholesky_rank1(self, L: np.ndarray, v: np.ndarray, 
                              alpha: float = 1.0) -> np.ndarray:
        """
        Rank-1 update to Cholesky factorization.
        
        Updates L such that L*L^T = A + alpha * v * v^T
        
        Args:
            L: Current Cholesky factor
            v: Update vector
            alpha: Update coefficient
            
        Returns:
            Updated Cholesky factor
        """
        # Simplified rank-1 update (for small perturbations)
        # Full implementation would use more sophisticated algorithm
        A = L @ L.T
        A_new = A + alpha * np.outer(v, v)
        return self.compute_cholesky(A_new)
    
    def solve_qp_interior_point(self, Q: np.ndarray, c: np.ndarray,
                               A: Optional[np.ndarray] = None,
                               b: Optional[np.ndarray] = None,
                               G: Optional[np.ndarray] = None,
                               h: Optional[np.ndarray] = None) -> Dict:
        """
        Solve QP using interior-point method (for dense problems).
        
        Minimize: (1/2) x^T Q x + c^T x
        Subject to: Ax = b, Gx <= h
        
        Args:
            Q: Quadratic coefficient matrix
            c: Linear coefficient vector
            A: Equality constraint matrix
            b: Equality constraint vector
            G: Inequality constraint matrix
            h: Inequality constraint vector
            
        Returns:
            Solution dictionary
        """
        n = len(c)
        x = cp.Variable(n)
        
        # Objective
        objective = cp.Minimize(0.5 * cp.quad_form(x, Q) + c.T @ x)
        
        # Constraints
        constraints = []
        if A is not None and b is not None:
            constraints.append(A @ x == b)
        if G is not None and h is not None:
            constraints.append(G @ x <= h)
        
        problem = cp.Problem(objective, constraints)
        
        try:
            problem.solve(solver=cp.OSQP, verbose=False)
            
            if problem.status in ['optimal', 'optimal_inaccurate']:
                return {
                    'status': 'optimal',
                    'x': x.value,
                    'objective_value': problem.value,
                    'dual_variables': None  # Could extract duals if needed
                }
            else:
                return {
                    'status': problem.status,
                    'x': None,
                    'objective_value': None
                }
        except Exception as e:
            return {
                'status': 'error',
                'error': str(e),
                'x': None
            }
    
    def solve_qp_active_set(self, Q: np.ndarray, c: np.ndarray,
                            A: Optional[np.ndarray] = None,
                            b: Optional[np.ndarray] = None,
                            lb: Optional[np.ndarray] = None,
                            ub: Optional[np.ndarray] = None) -> Dict:
        """
        Solve QP using active-set method (for sparse problems).
        
        Args:
            Q: Quadratic coefficient matrix
            c: Linear coefficient vector
            A: Equality constraint matrix
            b: Equality constraint vector
            lb: Lower bounds
            ub: Upper bounds
            
        Returns:
            Solution dictionary
        """
        from scipy.optimize import minimize
        
        n = len(c)
        
        def objective(x):
            return 0.5 * x.T @ Q @ x + c.T @ x
        
        def objective_grad(x):
            return Q @ x + c
        
        # Constraints
        constraints = []
        if A is not None and b is not None:
            constraints.append({
                'type': 'eq',
                'fun': lambda x: A @ x - b,
                'jac': lambda x: A
            })
        
        # Bounds
        bounds = []
        for i in range(n):
            lb_i = lb[i] if lb is not None else None
            ub_i = ub[i] if ub is not None else None
            bounds.append((lb_i, ub_i))
        
        # Initial guess
        x0 = np.zeros(n)
        if A is not None and b is not None:
            # Find feasible initial point
            try:
                x0 = np.linalg.solve(A, b)
            except:
                x0 = np.ones(n) / n
        
        try:
            result = minimize(
                objective,
                x0,
                method='SLSQP',
                jac=objective_grad,
                constraints=constraints,
                bounds=bounds,
                options={'maxiter': 1000}
            )
            
            if result.success:
                return {
                    'status': 'optimal',
                    'x': result.x,
                    'objective_value': result.fun
                }
            else:
                return {
                    'status': 'failed',
                    'x': result.x,
                    'objective_value': result.fun,
                    'message': result.message
                }
        except Exception as e:
            return {
                'status': 'error',
                'error': str(e),
                'x': None
            }
    
    def solve(self, Q: np.ndarray, c: np.ndarray, **kwargs) -> Dict:
        """
        Solve QP problem using appropriate method.
        
        Args:
            Q: Quadratic coefficient matrix
            c: Linear coefficient vector
            **kwargs: Additional arguments for constraints
            
        Returns:
            Solution dictionary
        """
        # Choose method based on problem size and sparsity
        n = Q.shape[0]
        
        if self.use_sparse or n > 500:
            # Use active-set method for large/sparse problems
            return self.solve_qp_active_set(Q, c, **kwargs)
        else:
            # Use interior-point method for small/dense problems
            return self.solve_qp_interior_point(Q, c, **kwargs)
    
    def warm_start(self, previous_solution: np.ndarray, 
                  problem_changes: Dict) -> np.ndarray:
        """
        Generate warm start for similar subproblem.
        
        Args:
            previous_solution: Solution from previous subproblem
            problem_changes: Dictionary describing changes
            
        Returns:
            Warm start vector
        """
        # Simple warm start: use previous solution
        # Could be improved with more sophisticated strategies
        return previous_solution.copy()
    
    def clear_cache(self):
        """Clear factorization cache."""
        self.cholesky_cache.clear()
        self.factorization_cache.clear()



