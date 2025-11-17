"""
Simple portfolio optimization example.
"""
import sys
import os
import numpy as np

# Add project root to path
project_root = os.path.dirname(os.path.dirname(__file__))
if project_root not in sys.path:
    sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.dirname(__file__))))

from backend.services.solver_service import SolverService


def main():
    """Run simple portfolio optimization."""
    print("Simple Portfolio Optimization Example")
    print("=" * 50)
    
    # Problem setup
    n_assets = 5
    assets = list(range(n_assets))
    
    # Expected returns (annualized)
    expected_returns = np.array([0.10, 0.12, 0.08, 0.15, 0.09])
    
    # Covariance matrix (annualized)
    np.random.seed(42)
    A = np.random.randn(n_assets, n_assets)
    covariance = A @ A.T * 0.01 + np.eye(n_assets) * 0.01
    
    # Constraints
    constraints = {
        'cardinality': 3,      # Maximum 3 assets
        'long_only': True,     # No short selling
        'max_weight': 0.5      # Maximum 50% per asset
    }
    
    # Solver options
    solver_options = {
        'max_nodes': 100,
        'time_limit': 30.0,
        'mip_gap': 0.01
    }
    
    # Solve
    print("\nSolving optimization problem...")
    service = SolverService()
    result = service.solve(
        assets=assets,
        expected_returns=expected_returns,
        covariance_matrix=covariance,
        constraints=constraints,
        solver_options=solver_options
    )
    
    # Display results
    print(f"\nStatus: {result['status']}")
    
    if result['status'] == 'optimal' and 'solution' in result:
        solution = np.array(result['solution'])
        print(f"\nOptimal Portfolio Weights:")
        for i, weight in enumerate(solution):
            if weight > 1e-6:
                print(f"  Asset {i}: {weight:.4f} ({weight*100:.2f}%)")
        
        print(f"\nTotal Weight: {np.sum(solution):.6f}")
        print(f"Number of Assets: {np.sum(solution > 1e-6)}")
        
        if 'objective_value' in result:
            print(f"Objective Value (Variance): {result['objective_value']:.6f}")
    
    print("\n" + "=" * 50)


if __name__ == "__main__":
    main()

