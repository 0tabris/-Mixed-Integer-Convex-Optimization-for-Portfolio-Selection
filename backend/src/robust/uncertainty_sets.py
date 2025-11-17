"""
Uncertainty sets for robust optimization.
"""
import numpy as np
from typing import Dict, Tuple, Optional
import cvxpy as cp


class UncertaintySet:
    """
    Base class for uncertainty sets.
    """
    pass


class EllipsoidalUncertainty:
    """
    Ellipsoidal uncertainty set.
    
    For returns: μ ∈ {μ₀ + P·u : ||u||₂ ≤ 1}
    where μ₀ is nominal return, P is shape matrix, u is uncertainty vector.
    """
    
    def __init__(self, nominal: np.ndarray, shape_matrix: np.ndarray):
        """
        Initialize ellipsoidal uncertainty set.
        
        Args:
            nominal: Nominal parameter (e.g., μ₀ for returns)
            shape_matrix: Shape matrix P (defines ellipsoid shape)
        """
        self.nominal = np.array(nominal)
        self.shape_matrix = np.array(shape_matrix)
        self.n = len(nominal)
        
        # Validate dimensions
        if self.shape_matrix.shape != (self.n, self.n):
            raise ValueError(f"Shape matrix must be {self.n}×{self.n}")
    
    def worst_case(self, direction: np.ndarray) -> np.ndarray:
        """
        Compute worst-case parameter in given direction.
        
        For max c^T μ subject to μ ∈ uncertainty set:
        worst_case = μ₀ - P·(P^T·c / ||P^T·c||)
        
        Args:
            direction: Direction vector c
            
        Returns:
            Worst-case parameter
        """
        P = self.shape_matrix
        Pc = P.T @ direction
        
        norm_Pc = np.linalg.norm(Pc)
        if norm_Pc < 1e-10:
            return self.nominal
        
        # Worst case: μ₀ - P·(P^T·c / ||P^T·c||)
        worst_case = self.nominal - P @ (Pc / norm_Pc)
        return worst_case
    
    def get_constraint(self, variable: cp.Variable, 
                      direction: Optional[np.ndarray] = None) -> cp.Constraint:
        """
        Get constraint representation for CVXPY.
        
        For constraint: c^T μ ≥ target, with μ ∈ uncertainty set
        Reformulated as: c^T μ₀ - ||P^T c|| ≥ target
        
        Args:
            variable: CVXPY variable for parameter
            direction: Direction vector c (if None, uses variable)
            
        Returns:
            Constraint
        """
        if direction is None:
            # Assume direction is the variable itself
            direction = np.ones(self.n)
        
        # Reformulation: c^T μ₀ - ||P^T c|| ≥ target
        # This is a second-order cone constraint
        Pc = self.shape_matrix.T @ direction
        nominal_term = direction @ self.nominal
        
        # For CVXPY, we use: c^T μ₀ - ||P^T c||_2
        # This is equivalent to: c^T μ₀ ≥ target + ||P^T c||_2
        return nominal_term >= cp.norm(Pc, 2)


class PolyhedralUncertainty:
    """
    Polyhedral uncertainty set.
    
    For returns: μ ∈ {μ : A·μ ≤ b}
    Budget of uncertainty (Bertsimas-Sim): |μ_i - μ₀_i| ≤ δ_i, Σᵢ |μ_i - μ₀_i|/δ_i ≤ Γ
    """
    
    def __init__(self, nominal: np.ndarray,
                 A: Optional[np.ndarray] = None,
                 b: Optional[np.ndarray] = None,
                 budget: Optional[float] = None,
                 deviations: Optional[np.ndarray] = None):
        """
        Initialize polyhedral uncertainty set.
        
        Args:
            nominal: Nominal parameter μ₀
            A: Constraint matrix (for general polyhedron)
            b: Constraint vector
            budget: Budget of uncertainty Γ (Bertsimas-Sim)
            deviations: Maximum deviations δ_i
        """
        self.nominal = np.array(nominal)
        self.n = len(nominal)
        self.A = A
        self.b = b
        self.budget = budget
        self.deviations = deviations if deviations is not None else np.ones(self.n)
        
        # If budget is specified, use Bertsimas-Sim formulation
        if budget is not None:
            self.use_budget = True
        else:
            self.use_budget = False
    
    def worst_case(self, direction: np.ndarray) -> np.ndarray:
        """
        Compute worst-case parameter in given direction.
        
        For budget of uncertainty:
        worst_case_i = μ₀_i - sign(c_i) * min(δ_i, remaining_budget * δ_i)
        
        Args:
            direction: Direction vector c
            
        Returns:
            Worst-case parameter
        """
        if self.use_budget:
            # Bertsimas-Sim: allocate budget to worst directions
            worst_case = self.nominal.copy()
            remaining_budget = self.budget
            
            # Sort by impact: |c_i| * δ_i
            impacts = np.abs(direction) * self.deviations
            sorted_indices = np.argsort(-impacts)  # Descending
            
            for i in sorted_indices:
                if remaining_budget <= 0:
                    break
                
                # Allocate budget to this component
                allocation = min(1.0, remaining_budget)
                worst_case[i] = self.nominal[i] - np.sign(direction[i]) * allocation * self.deviations[i]
                remaining_budget -= allocation
        else:
            # General polyhedron: solve LP
            # For now, use simple box constraints
            worst_case = self.nominal - np.sign(direction) * self.deviations
        
        return worst_case
    
    def get_constraint(self, variable: cp.Variable,
                      direction: Optional[np.ndarray] = None,
                      target: float = 0.0) -> cp.Constraint:
        """
        Get constraint representation for CVXPY.
        
        For budget of uncertainty:
        c^T μ₀ - Γ * max_i(|c_i| * δ_i) ≥ target
        
        Args:
            variable: CVXPY variable
            direction: Direction vector c
            target: Target value
            
        Returns:
            Constraint
        """
        if direction is None:
            direction = np.ones(self.n)
        
        if self.use_budget:
            # Bertsimas-Sim reformulation
            # c^T μ₀ - Γ * max_i(|c_i| * δ_i) ≥ target
            nominal_term = direction @ self.nominal
            max_deviation = cp.max(cp.multiply(np.abs(direction), self.deviations))
            robust_term = self.budget * max_deviation
            
            return nominal_term - robust_term >= target
        else:
            # General polyhedron: A·μ ≤ b
            if self.A is not None and self.b is not None:
                return self.A @ variable <= self.b
            else:
                # Box constraints: |μ - μ₀| ≤ δ
                return cp.abs(variable - self.nominal) <= self.deviations


class CovarianceUncertainty:
    """
    Uncertainty set for covariance matrix.
    
    Ellipsoidal: Σ ∈ {Σ₀ + Δ : ||Δ||_F ≤ ρ}
    where ||·||_F is Frobenius norm.
    """
    
    def __init__(self, nominal: np.ndarray, radius: float):
        """
        Initialize covariance uncertainty set.
        
        Args:
            nominal: Nominal covariance matrix Σ₀
            radius: Uncertainty radius ρ
        """
        self.nominal = np.array(nominal)
        self.radius = radius
        self.n = nominal.shape[0]
    
    def worst_case_variance(self, weights: np.ndarray) -> float:
        """
        Compute worst-case variance for given weights.
        
        Worst-case: w^T (Σ₀ + ρ·I) w = w^T Σ₀ w + ρ·||w||²
        
        Args:
            weights: Portfolio weights
            
        Returns:
            Worst-case variance
        """
        nominal_variance = weights.T @ self.nominal @ weights
        robust_term = self.radius * np.sum(weights ** 2)
        return float(nominal_variance + robust_term)
    
    def get_constraint(self, weights: cp.Variable) -> cp.Expression:
        """
        Get worst-case variance expression.
        
        Args:
            weights: Portfolio weight variables
            
        Returns:
            Worst-case variance expression
        """
        nominal_variance = cp.quad_form(weights, self.nominal)
        robust_term = self.radius * cp.sum_squares(weights)
        return nominal_variance + robust_term



