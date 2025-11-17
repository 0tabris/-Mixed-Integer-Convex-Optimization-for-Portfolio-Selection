"""
Problem builder for portfolio optimization.
"""
import numpy as np
from typing import Dict, List, Optional, Tuple
import cvxpy as cp

from backend.src.constraints.handler import ConstraintHandler
from backend.src.constraints.transaction_costs import TransactionCosts
from backend.src.constraints.sector import SectorConstraints
from backend.src.constraints.regulatory import RegulatoryConstraints


class ProblemBuilder:
    """
    Builds portfolio optimization problems with all constraints.
    """
    
    def __init__(self, problem_data: Dict):
        """
        Initialize problem builder.
        
        Args:
            problem_data: Problem data dictionary containing:
                - covariance: covariance matrix or factor model
                - expected_returns: expected returns vector
                - constraints: constraint specifications
        """
        self.problem_data = problem_data
        self.covariance = problem_data.get('covariance')
        self.expected_returns = np.array(problem_data['expected_returns'])
        self.n = len(self.expected_returns)
        self.constraints_config = problem_data.get('constraints', {})
        
        # Initialize constraint handler
        initial_weights = problem_data.get('initial_weights')
        self.constraint_handler = ConstraintHandler.from_dict(
            self.constraints_config,
            self.n,
            initial_weights
        )
    
    def build_miqp_problem(self, include_costs: bool = True) -> Dict:
        """
        Build MIQP problem with all constraints.
        
        Args:
            include_costs: Whether to include transaction costs in objective
            
        Returns:
            Dictionary with problem components
        """
        # Decision variables
        w = cp.Variable(self.n, name='weights')
        z = cp.Variable(self.n, boolean=True, name='selection')
        
        # Objective: minimize risk
        if isinstance(self.covariance, dict) and 'factor' in self.covariance:
            F = self.covariance['factor']
            D = self.covariance['diagonal']
            risk = cp.sum_squares(F.T @ w) + cp.quad_form(w, cp.diag(D))
        else:
            risk = cp.quad_form(w, self.covariance)
        
        # Add transaction costs if specified
        cost_multiplier = self.constraints_config.get('cost_multiplier', 0.0)
        if include_costs and cost_multiplier > 0:
            cost, cost_constraints = self.constraint_handler.add_cost_to_objective(
                w, z, cost_multiplier
            )
            objective = cp.Minimize(risk + cost)
        else:
            objective = cp.Minimize(risk)
            cost_constraints = []
        
        # Constraints
        constraints = []
        
        # Linking constraints: w_i = 0 if z_i = 0
        M = self.constraints_config.get('big_m', 1.0)
        constraints.append(w <= M * z)
        if self.constraint_handler.regulatory_constraints and not self.constraint_handler.regulatory_constraints.long_only:
            constraints.append(w >= -M * z)
        
        # Budget constraint
        constraints.append(cp.sum(w) == 1.0)
        
        # Cardinality constraint
        K = self.constraints_config.get('cardinality', self.n)
        constraints.append(cp.sum(z) <= K)
        
        # Return constraint
        if 'return_target' in self.constraints_config:
            constraints.append(self.expected_returns @ w >= self.constraints_config['return_target'])
        
        # Add all constraint handler constraints
        constraints.extend(self.constraint_handler.get_all_constraints(w, z))
        
        # Add transaction cost constraints
        constraints.extend(cost_constraints)
        
        # Create problem
        problem = cp.Problem(objective, constraints)
        
        return {
            'problem': problem,
            'variables': {'w': w, 'z': z},
            'objective': objective,
            'constraints': constraints,
            'constraint_handler': self.constraint_handler
        }
    
    def build_relaxed_problem(self) -> Dict:
        """
        Build continuous relaxation of the problem.
        
        Returns:
            Dictionary with relaxed problem components
        """
        # Decision variables (z relaxed to [0,1])
        w = cp.Variable(self.n, name='weights')
        z = cp.Variable(self.n, name='selection')
        
        # Objective
        if isinstance(self.covariance, dict) and 'factor' in self.covariance:
            F = self.covariance['factor']
            D = self.covariance['diagonal']
            risk = cp.sum_squares(F.T @ w) + cp.quad_form(w, cp.diag(D))
        else:
            risk = cp.quad_form(w, self.covariance)
        
        objective = cp.Minimize(risk)
        
        # Constraints
        constraints = []
        
        # Relaxed binary constraints
        constraints.append(z >= 0)
        constraints.append(z <= 1)
        
        # Linking constraints
        M = self.constraints_config.get('big_m', 1.0)
        constraints.append(w <= M * z)
        if self.constraint_handler.regulatory_constraints and not self.constraint_handler.regulatory_constraints.long_only:
            constraints.append(w >= -M * z)
        
        # Budget constraint
        constraints.append(cp.sum(w) == 1.0)
        
        # Cardinality constraint (relaxed)
        K = self.constraints_config.get('cardinality', self.n)
        constraints.append(cp.sum(z) <= K)
        
        # Return constraint
        if 'return_target' in self.constraints_config:
            constraints.append(self.expected_returns @ w >= self.constraints_config['return_target'])
        
        # Add all constraint handler constraints
        constraints.extend(self.constraint_handler.get_all_constraints(w, z))
        
        # Create problem
        problem = cp.Problem(objective, constraints)
        
        return {
            'problem': problem,
            'variables': {'w': w, 'z': z},
            'objective': objective,
            'constraints': constraints,
            'constraint_handler': self.constraint_handler
        }
    
    def validate_problem(self) -> Tuple[bool, List[str]]:
        """
        Validate problem feasibility and consistency.
        
        Returns:
            Tuple of (is_valid, list of errors)
        """
        errors = []
        
        # Check covariance matrix
        if isinstance(self.covariance, dict):
            if 'factor' not in self.covariance:
                errors.append("Factor model must have 'factor' key")
            if 'diagonal' not in self.covariance:
                errors.append("Factor model must have 'diagonal' key")
        else:
            if self.covariance.shape != (self.n, self.n):
                errors.append(f"Covariance matrix shape mismatch: {self.covariance.shape} != ({self.n}, {self.n})")
        
        # Check expected returns
        if len(self.expected_returns) != self.n:
            errors.append(f"Expected returns length mismatch: {len(self.expected_returns)} != {self.n}")
        
        # Check cardinality
        K = self.constraints_config.get('cardinality', self.n)
        if K < 1 or K > self.n:
            errors.append(f"Cardinality must be between 1 and {self.n}, got {K}")
        
        # Check sector constraints
        if self.constraint_handler.sector_constraints:
            for sector, cap in self.constraint_handler.sector_constraints.sector_caps.items():
                if cap < 0 or cap > 1:
                    errors.append(f"Sector cap for {sector} must be between 0 and 1, got {cap}")
        
        # Check return target
        if 'return_target' in self.constraints_config:
            max_return = np.max(self.expected_returns)
            if self.constraints_config['return_target'] > max_return:
                errors.append(f"Return target {self.constraints_config['return_target']} exceeds maximum return {max_return}")
        
        return len(errors) == 0, errors
    
    def get_problem_info(self) -> Dict:
        """
        Get information about the problem.
        
        Returns:
            Dictionary with problem information
        """
        info = {
            'n_assets': self.n,
            'has_factor_model': isinstance(self.covariance, dict),
            'constraint_info': self.constraint_handler.get_constraint_info()
        }
        
        return info



