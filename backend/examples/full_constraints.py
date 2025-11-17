"""
Portfolio optimization with all constraint types.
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
    """Run optimization with all constraint types."""
    print("Portfolio Optimization with Full Constraints")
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
    
    # Comprehensive constraints
    constraints = {
        # Basic constraints
        'cardinality': 5,
        'long_only': True,
        'max_weight': 0.3,
        'min_weight': 0.05,
        
        # Sector constraints
        'sector': {
            'sector_mapping': {
                'technology': [0, 1, 2],
                'finance': [3, 4, 5],
                'healthcare': [6, 7, 8, 9]
            },
            'sector_caps': {
                'technology': 0.5,
                'finance': 0.4,
                'healthcare': 0.4
            },
            'sector_floors': {
                'technology': 0.2
            }
        },
        
        # Transaction costs
        'transaction_costs': {
            'fixed_cost': 0.001,
            'proportional_cost': 0.001
        },
        
        # Regulatory constraints
        'regulatory': {
            'max_weight': 0.3,
            'max_leverage': 1.0
        }
    }
    
    # Solve
    print("\nSolving with comprehensive constraints...")
    service = SolverService()
    result = service.solve(
        assets=assets,
        expected_returns=expected_returns,
        covariance_matrix=covariance,
        constraints=constraints,
        solver_options={'max_nodes': 200, 'time_limit': 60.0}
    )
    
    # Display results
    print(f"\nStatus: {result['status']}")
    
    if result['status'] in ['optimal', 'feasible'] and 'solution' in result:
        solution = np.array(result['solution'])
        
        print(f"\nPortfolio Weights:")
        for i, weight in enumerate(solution):
            if weight > 1e-6:
                print(f"  Asset {i}: {weight:.4f} ({weight*100:.2f}%)")
        
        # Check constraints
        print(f"\nConstraint Satisfaction:")
        print(f"  Budget: {np.sum(solution):.6f} (target: 1.0)")
        print(f"  Cardinality: {np.sum(solution > 1e-6)} (max: {constraints['cardinality']})")
        print(f"  Max Weight: {np.max(solution):.4f} (max: {constraints['max_weight']})")
        
        # Sector weights
        if 'sector' in constraints:
            sector_mapping = constraints['sector']['sector_mapping']
            print(f"\nSector Weights:")
            for sector, indices in sector_mapping.items():
                sector_weight = np.sum(solution[indices])
                cap = constraints['sector']['sector_caps'].get(sector, 1.0)
                print(f"  {sector}: {sector_weight:.4f} (cap: {cap:.2f})")
    
    print("\n" + "=" * 50)


if __name__ == "__main__":
    main()

