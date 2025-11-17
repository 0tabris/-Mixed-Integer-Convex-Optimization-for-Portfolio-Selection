"""
Robust optimization formulations.
"""
import numpy as np
from typing import Dict, Optional
import cvxpy as cp

from backend.src.robust.uncertainty_sets import (
    EllipsoidalUncertainty,
    PolyhedralUncertainty,
    CovarianceUncertainty
)


class RobustFormulation:
    """
    Robust optimization formulation for portfolio problems.
    """
    
    def __init__(self, problem_data: Dict):
        """
        Initialize robust formulation.
        
        Args:
            problem_data: Problem data dictionary
        """
        self.problem_data = problem_data
        self.expected_returns = np.array(problem_data['expected_returns'])
        self.covariance = problem_data.get('covariance')
        self.constraints = problem_data.get('constraints', {})
        self.n = len(self.expected_returns)
        
        # Uncertainty sets (to be set)
        self.returns_uncertainty: Optional[EllipsoidalUncertainty] = None
        self.covariance_uncertainty: Optional[CovarianceUncertainty] = None
    
    def set_returns_uncertainty(self, uncertainty_type: str, **kwargs):
        """
        Set uncertainty set for expected returns.
        
        Args:
            uncertainty_type: 'ellipsoidal' or 'polyhedral'
            **kwargs: Parameters for uncertainty set
        """
        if uncertainty_type == 'ellipsoidal':
            nominal = kwargs.get('nominal', self.expected_returns)
            shape_matrix = kwargs.get('shape_matrix')
            if shape_matrix is None:
                # Default: diagonal with uncertainty radius
                radius = kwargs.get('radius', 0.1)
                shape_matrix = radius * np.eye(self.n)
            self.returns_uncertainty = EllipsoidalUncertainty(nominal, shape_matrix)
        
        elif uncertainty_type == 'polyhedral':
            nominal = kwargs.get('nominal', self.expected_returns)
            budget = kwargs.get('budget', 1.0)
            deviations = kwargs.get('deviations', 0.1 * np.abs(nominal))
            self.returns_uncertainty = PolyhedralUncertainty(
                nominal, budget=budget, deviations=deviations
            )
    
    def set_covariance_uncertainty(self, radius: float):
        """
        Set uncertainty set for covariance matrix.
        
        Args:
            radius: Uncertainty radius
        """
        if isinstance(self.covariance, dict):
            # Factor model: handle differently
            # For now, use nominal
            cov_nominal = np.eye(self.n) * 0.01  # Placeholder
        else:
            cov_nominal = self.covariance
        
        self.covariance_uncertainty = CovarianceUncertainty(cov_nominal, radius)
    
    def build_robust_problem(self, w: cp.Variable, z: cp.Variable) -> Dict:
        """
        Build robust optimization problem.
        
        Args:
            w: Weight variables
            z: Binary selection variables
            
        Returns:
            Problem dictionary
        """
        # Objective: minimize worst-case risk
        if self.covariance_uncertainty:
            # Worst-case variance
            if isinstance(self.covariance, dict) and 'factor' in self.covariance:
                # Factor model with uncertainty
                F = self.covariance['factor']
                D = self.covariance['diagonal']
                # Nominal: w^T (F F^T + D) w
                # Robust: add uncertainty term
                nominal_risk = cp.sum_squares(F.T @ w) + cp.quad_form(w, cp.diag(D))
                robust_term = self.covariance_uncertainty.radius * cp.sum_squares(w)
                risk = nominal_risk + robust_term
            else:
                # Full covariance with uncertainty
                risk = self.covariance_uncertainty.get_constraint(w)
        else:
            # Nominal risk
            if isinstance(self.covariance, dict) and 'factor' in self.covariance:
                F = self.covariance['factor']
                D = self.covariance['diagonal']
                risk = cp.sum_squares(F.T @ w) + cp.quad_form(w, cp.diag(D))
            else:
                risk = cp.quad_form(w, self.covariance)
        
        objective = cp.Minimize(risk)
        
        # Constraints
        constraint_list = []
        
        # Linking constraints
        M = self.constraints.get('big_m', 1.0)
        constraint_list.append(w <= M * z)
        if self.constraints.get('long_only', True):
            constraint_list.append(w >= 0)
        
        # Budget constraint
        constraint_list.append(cp.sum(w) == 1.0)
        
        # Cardinality constraint
        K = self.constraints.get('cardinality', self.n)
        constraint_list.append(cp.sum(z) <= K)
        
        # Robust return constraint
        if 'return_target' in self.constraints and self.returns_uncertainty:
            target = self.constraints['return_target']
            # Worst-case return ≥ target
            if isinstance(self.returns_uncertainty, EllipsoidalUncertainty):
                # Reformulation: μ₀^T w - ||P^T w|| ≥ target
                nominal_return = self.expected_returns @ w
                P = self.returns_uncertainty.shape_matrix
                robust_term = cp.norm(P.T @ w, 2)
                constraint_list.append(nominal_return - robust_term >= target)
            elif isinstance(self.returns_uncertainty, PolyhedralUncertainty):
                # Budget of uncertainty reformulation
                nominal_return = self.expected_returns @ w
                if self.returns_uncertainty.use_budget:
                    max_deviation = cp.max(cp.multiply(
                        np.abs(w),
                        self.returns_uncertainty.deviations
                    ))
                    robust_term = self.returns_uncertainty.budget * max_deviation
                    constraint_list.append(nominal_return - robust_term >= target)
                else:
                    # General polyhedron
                    constraint_list.append(nominal_return >= target)
        elif 'return_target' in self.constraints:
            # Nominal return constraint
            constraint_list.append(self.expected_returns @ w >= self.constraints['return_target'])
        
        # Sector constraints
        if 'sector' in self.constraints and 'sector_mapping' in self.constraints:
            for sector, cap in self.constraints.get('sector_caps', {}).items():
                sector_indices = self.constraints['sector_mapping'].get(sector, [])
                if sector_indices:
                    constraint_list.append(cp.sum(w[sector_indices]) <= cap)
        
        # Concentration limits
        if 'max_weight' in self.constraints:
            constraint_list.append(w <= self.constraints['max_weight'])
        
        # Create problem
        problem = cp.Problem(objective, constraint_list)
        
        return {
            'problem': problem,
            'variables': {'w': w, 'z': z},
            'objective': objective,
            'constraints': constraint_list
        }
    
    def build_robust_relaxation(self, w: cp.Variable, z: cp.Variable) -> Dict:
        """
        Build continuous relaxation of robust problem.
        
        Args:
            w: Weight variables
            z: Binary selection variables (relaxed)
            
        Returns:
            Relaxed problem dictionary
        """
        # Relax z to [0,1]
        z_relaxed = cp.Variable(self.n, name='selection')
        
        problem_dict = self.build_robust_problem(w, z_relaxed)
        
        # Add relaxed binary constraints
        problem_dict['constraints'].append(z_relaxed >= 0)
        problem_dict['constraints'].append(z_relaxed <= 1)
        problem_dict['variables']['z'] = z_relaxed
        
        return problem_dict



