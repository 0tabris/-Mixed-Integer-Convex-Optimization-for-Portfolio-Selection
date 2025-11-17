"""
Robust optimization example.
"""
import sys
import os
import numpy as np

# Add project root to path
project_root = os.path.dirname(os.path.dirname(__file__))
if project_root not in sys.path:
    sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.dirname(__file__))))

from backend.services.solver_service import SolverService
from backend.services.robust_service import RobustService


def main():
    """Run robust optimization example."""
    print("Robust Optimization Example")
    print("=" * 50)
    
    # Problem setup
    n_assets = 10
    assets = list(range(n_assets))
    
    # Expected returns
    np.random.seed(42)
    expected_returns = np.random.uniform(0.05, 0.15, n_assets)
    
    # Covariance matrix
    A = np.random.randn(n_assets, n_assets)
    covariance = A @ A.T * 0.01 + np.eye(n_assets) * 0.01
    
    # Constraints
    constraints = {
        'cardinality': 5,
        'long_only': True,
        'max_weight': 0.3
    }
    
    problem_data = {
        'n_assets': n_assets,
        'expected_returns': expected_returns.tolist(),
        'covariance': covariance.tolist(),
        'constraints': constraints
    }
    
    # Solve nominal problem
    print("\nSolving nominal problem...")
    solver_service = SolverService()
    nominal_result = solver_service.solve(
        assets=assets,
        expected_returns=expected_returns,
        covariance_matrix=covariance,
        constraints=constraints
    )
    
    print(f"Nominal Status: {nominal_result['status']}")
    if 'objective_value' in nominal_result:
        print(f"Nominal Objective: {nominal_result['objective_value']:.6f}")
    
    # Solve robust problem
    print("\nSolving robust problem...")
    robust_service = RobustService()
    
    robust_config = {
        'returns_uncertainty': {
            'type': 'ellipsoidal',
            'radius': 0.1
        },
        'covariance_uncertainty': {
            'radius': 0.05
        }
    }
    
    robust_result = robust_service.solve_robust(
        problem_data=problem_data,
        robust_config=robust_config
    )
    
    print(f"Robust Status: {robust_result['status']}")
    if 'objective_value' in robust_result:
        print(f"Robust Objective: {robust_result['objective_value']:.6f}")
    
    # Compare
    print("\n" + "=" * 50)
    print("COMPARISON")
    print("=" * 50)
    
    if (nominal_result.get('objective_value') and 
        robust_result.get('objective_value')):
        nominal_obj = nominal_result['objective_value']
        robust_obj = robust_result['objective_value']
        increase = (robust_obj - nominal_obj) / nominal_obj * 100
        
        print(f"\nNominal Objective: {nominal_obj:.6f}")
        print(f"Robust Objective: {robust_obj:.6f}")
        print(f"Increase: {increase:.2f}%")
        print("\nThe robust solution is more conservative,")
        print("accounting for uncertainty in returns and covariance.")
    
    # Sensitivity analysis
    print("\n" + "=" * 50)
    print("SENSITIVITY ANALYSIS")
    print("=" * 50)
    
    uncertainty_levels = [0.05, 0.1, 0.15, 0.2]
    sensitivity = robust_service.sensitivity_analysis(
        problem_data=problem_data,
        robust_config=robust_config,
        uncertainty_levels=uncertainty_levels
    )
    
    print("\nUncertainty Level | Objective Value")
    print("-" * 40)
    for item in sensitivity['sensitivity_analysis']:
        level = item['uncertainty_level']
        obj = item.get('objective_value', 'N/A')
        if isinstance(obj, (int, float)):
            print(f"      {level:.2f}      |    {obj:.6f}")
        else:
            print(f"      {level:.2f}      |    {obj}")
    
    print("\n" + "=" * 50)


if __name__ == "__main__":
    main()

