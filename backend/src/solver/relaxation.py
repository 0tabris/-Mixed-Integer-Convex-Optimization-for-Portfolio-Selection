"""
Convex relaxation implementation with perspective cuts and bound tightening.
"""
import numpy as np
from typing import Dict, List, Tuple, Optional
from scipy.optimize import minimize
import cvxpy as cp


class ConvexRelaxation:
    """
    Handles convex relaxation of mixed-integer portfolio optimization problems.
    """
    
    def __init__(self, problem_data: Dict):
        """
        Initialize relaxation with problem data.
        
        Args:
            problem_data: Dictionary containing:
                - covariance: covariance matrix or factor model
                - expected_returns: expected returns vector
                - constraints: constraint specifications
        """
        self.problem_data = problem_data
        self.covariance = problem_data.get('covariance')
        self.expected_returns = problem_data.get('expected_returns')
        self.constraints = problem_data.get('constraints', {})
        self.perspective_cuts = []
        
    def continuous_relaxation(self, binary_vars: List[int]) -> Dict:
        """
        Create continuous relaxation by dropping integer constraints.
        
        Args:
            binary_vars: List of indices for binary variables
            
        Returns:
            Dictionary with relaxed problem formulation
        """
        n = len(self.expected_returns)
        
        # Decision variables: weights (continuous) and selection (relaxed to [0,1])
        w = cp.Variable(n, name='weights')
        z = cp.Variable(n, name='selection')
        
        # Objective: minimize risk (variance)
        if isinstance(self.covariance, dict) and 'factor' in self.covariance:
            # Factor model: Σ = F·Fᵀ + D
            F = self.covariance['factor']
            D = self.covariance['diagonal']
            risk = cp.sum_squares(F.T @ w) + cp.quad_form(w, cp.diag(D))
        else:
            # Full covariance matrix
            risk = cp.quad_form(w, self.covariance)
        
        objective = cp.Minimize(risk)
        
        # Constraints
        constraints = []
        
        # Relaxed binary constraints: 0 <= z <= 1
        constraints.append(z >= 0)
        constraints.append(z <= 1)
        
        # Linking constraints: w_i = 0 if z_i = 0
        # Relaxed: w_i <= M * z_i for large M
        M = self.constraints.get('big_m', 1.0)
        constraints.append(w <= M * z)
        constraints.append(w >= -M * z)  # For long-short portfolios
        
        # Budget constraint
        constraints.append(cp.sum(w) == 1.0)
        
        # Long-only constraint (if specified)
        if self.constraints.get('long_only', True):
            constraints.append(w >= 0)
        
        # Cardinality constraint (relaxed)
        K = self.constraints.get('cardinality', n)
        constraints.append(cp.sum(z) <= K)
        
        # Return constraint (if specified)
        if 'return_target' in self.constraints:
            constraints.append(self.expected_returns @ w >= self.constraints['return_target'])
        
        # Sector constraints (if specified)
        if 'sector_caps' in self.constraints:
            for sector, cap in self.constraints['sector_caps'].items():
                sector_indices = self.constraints['sector_mapping'].get(sector, [])
                if sector_indices:
                    constraints.append(cp.sum(w[sector_indices]) <= cap)
        
        # Concentration limits
        if 'max_weight' in self.constraints:
            constraints.append(w <= self.constraints['max_weight'])
        
        problem = cp.Problem(objective, constraints)
        
        return {
            'problem': problem,
            'variables': {'w': w, 'z': z},
            'objective': objective,
            'constraints': constraints
        }
    
    def add_perspective_cuts(self, w: np.ndarray, z: np.ndarray, 
                            relaxation_result: Dict) -> List[Dict]:
        """
        Generate perspective cuts to strengthen relaxation.
        
        For terms like z_i * w_i^2, add perspective cuts:
        w_i^2 <= M^2 * z_i
        
        Args:
            w: Current weight solution
            z: Current selection solution
            relaxation_result: Result from continuous relaxation
            
        Returns:
            List of perspective cut constraints
        """
        cuts = []
        n = len(w)
        M = self.constraints.get('big_m', 1.0)
        
        # Generate perspective cuts for fractional z_i
        for i in range(n):
            if 0 < z[i] < 1:  # Fractional selection variable
                # Perspective cut: w_i^2 <= M^2 * z_i
                # Linearized: |w_i| <= M * sqrt(z_i) ≈ M * z_i (for small z_i)
                # More accurate: w_i^2 <= M^2 * z_i
                cut = {
                    'type': 'perspective',
                    'index': i,
                    'constraint': f'w_{i}^2 <= {M**2} * z_{i}',
                    'coefficient': M**2
                }
                cuts.append(cut)
        
        self.perspective_cuts.extend(cuts)
        return cuts
    
    def feasibility_based_bound_tightening(self, w_bounds: Dict, 
                                          z_bounds: Dict) -> Tuple[Dict, Dict]:
        """
        Feasibility-Based Bound Tightening (FBBT).
        
        Args:
            w_bounds: Dictionary of weight bounds {i: (lb, ub)}
            z_bounds: Dictionary of selection bounds {i: (lb, ub)}
            
        Returns:
            Tightened bounds for w and z
        """
        tightened_w = w_bounds.copy()
        tightened_z = z_bounds.copy()
        M = self.constraints.get('big_m', 1.0)
        
        # If z_i = 0, then w_i must be 0
        for i in z_bounds:
            if z_bounds[i][1] == 0:  # z_i upper bound is 0
                tightened_w[i] = (0.0, 0.0)
            elif z_bounds[i][0] == 1:  # z_i lower bound is 1
                # w_i can be non-zero
                pass
        
        # If w_i != 0, then z_i must be >= |w_i| / M
        for i in w_bounds:
            w_lb, w_ub = w_bounds[i]
            if abs(w_ub) > 1e-6 or abs(w_lb) > 1e-6:
                min_z = max(abs(w_lb), abs(w_ub)) / M
                if min_z > tightened_z[i][0]:
                    tightened_z[i] = (min_z, tightened_z[i][1])
        
        return tightened_w, tightened_z
    
    def optimality_based_bound_tightening(self, relaxation_result: Dict,
                                         incumbent_value: float) -> Dict:
        """
        Optimality-Based Bound Tightening (OBBT).
        
        Args:
            relaxation_result: Result from continuous relaxation
            incumbent_value: Best known feasible solution value
            
        Returns:
            Tightened bounds
        """
        # This would require solving additional optimization problems
        # For now, return original bounds
        # TODO: Implement OBBT with additional optimization calls
        return {}
    
    def solve_relaxation(self, binary_vars: List[int]) -> Dict:
        """
        Solve the continuous relaxation.
        
        Args:
            binary_vars: List of binary variable indices
            
        Returns:
            Solution dictionary with:
                - status: Problem status
                - objective_value: Objective value
                - weights: Optimal weights
                - selection: Optimal selection variables
                - gap: Optimality gap (if incumbent known)
        """
        relaxed = self.continuous_relaxation(binary_vars)
        problem = relaxed['problem']
        
        try:
            problem.solve(solver=cp.OSQP, verbose=False)
            
            if problem.status in ['optimal', 'optimal_inaccurate']:
                w_sol = relaxed['variables']['w'].value
                z_sol = relaxed['variables']['z'].value
                
                # Generate perspective cuts
                cuts = self.add_perspective_cuts(w_sol, z_sol, relaxed)
                
                return {
                    'status': 'optimal',
                    'objective_value': problem.value,
                    'weights': w_sol,
                    'selection': z_sol,
                    'perspective_cuts': cuts,
                    'relaxation': relaxed
                }
            else:
                return {
                    'status': problem.status,
                    'objective_value': None,
                    'weights': None,
                    'selection': None
                }
        except Exception as e:
            return {
                'status': 'error',
                'error': str(e),
                'objective_value': None
            }
    
    def get_relaxation_quality(self, relaxation_value: float, 
                              integer_value: Optional[float]) -> float:
        """
        Compute relaxation quality (gap).
        
        Args:
            relaxation_value: Objective value from relaxation
            integer_value: Objective value from integer solution
            
        Returns:
            Optimality gap percentage
        """
        if integer_value is None:
            return float('inf')
        
        if abs(integer_value) < 1e-10:
            return 0.0
        
        gap = abs(relaxation_value - integer_value) / abs(integer_value) * 100
        return gap



