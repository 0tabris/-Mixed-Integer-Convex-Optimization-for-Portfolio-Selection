"""
Test problem generation for benchmarking.
"""
import numpy as np
import pandas as pd
from typing import Dict, List, Optional, Tuple
import os
import sys

# Add project root to path
project_root = os.path.dirname(os.path.dirname(__file__))
if project_root not in sys.path:
    sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.dirname(__file__))))


class ProblemGenerator:
    """
    Generate test problems for benchmarking.
    """
    
    def __init__(self, seed: Optional[int] = None):
        """
        Initialize problem generator.
        
        Args:
            seed: Random seed for reproducibility
        """
        if seed is not None:
            np.random.seed(seed)
        self.seed = seed
    
    def generate_synthetic_problem(self, n_assets: int,
                                   n_factors: Optional[int] = None,
                                   cardinality: Optional[int] = None,
                                   constraint_tightness: float = 0.5,
                                   return_scale: float = 0.1,
                                   risk_scale: float = 0.2) -> Dict:
        """
        Generate synthetic portfolio optimization problem.
        
        Args:
            n_assets: Number of assets
            n_factors: Number of factors (for factor model, None for full covariance)
            cardinality: Cardinality constraint (default: n_assets // 10)
            constraint_tightness: Tightness of constraints (0-1)
            return_scale: Scale of expected returns
            risk_scale: Scale of risk (covariance)
            
        Returns:
            Problem dictionary
        """
        if cardinality is None:
            cardinality = max(1, n_assets // 10)
        
        # Generate expected returns
        expected_returns = np.random.normal(return_scale, return_scale * 0.5, n_assets)
        expected_returns = np.maximum(expected_returns, 0.01)  # Ensure positive
        
        # Generate covariance matrix
        if n_factors is None:
            # Full covariance matrix
            # Generate positive definite matrix
            A = np.random.randn(n_assets, n_assets)
            covariance = A @ A.T * risk_scale
            covariance = covariance + np.eye(n_assets) * 0.01  # Ensure positive definite
            factor_model = None
        else:
            # Factor model
            n_factors = min(n_factors, n_assets)
            factor_loadings = np.random.randn(n_assets, n_factors) * risk_scale
            factor_cov = np.eye(n_factors)
            specific_risk = np.random.uniform(0.01, 0.05, n_assets)
            
            factor_model = {
                'factor': factor_loadings,
                'factor_covariance': factor_cov,
                'diagonal': specific_risk
            }
            covariance = None
        
        # Generate constraints
        constraints = {
            'cardinality': cardinality,
            'long_only': True,
            'budget': 1.0,
            'max_weight': 0.1 + constraint_tightness * 0.1,  # 0.1 to 0.2
            'min_weight': 0.0
        }
        
        # Generate known optimal solution (for validation)
        # Simple greedy selection
        sharpe_ratios = expected_returns / np.sqrt(np.diag(covariance) if covariance is not None else specific_risk)
        top_indices = np.argsort(-sharpe_ratios)[:cardinality]
        
        optimal_weights = np.zeros(n_assets)
        optimal_weights[top_indices] = 1.0 / cardinality
        optimal_objective = self._compute_objective(
            optimal_weights, expected_returns, covariance, factor_model
        )
        
        return {
            'n_assets': n_assets,
            'expected_returns': expected_returns.tolist(),
            'covariance': covariance.tolist() if covariance is not None else None,
            'factor_model': factor_model,
            'constraints': constraints,
            'optimal_solution': {
                'weights': optimal_weights.tolist(),
                'objective_value': optimal_objective
            },
            'metadata': {
                'type': 'synthetic',
                'seed': self.seed,
                'n_factors': n_factors
            }
        }
    
    def _compute_objective(self, weights: np.ndarray,
                          expected_returns: np.ndarray,
                          covariance: Optional[np.ndarray],
                          factor_model: Optional[Dict]) -> float:
        """Compute objective value (variance)."""
        if factor_model is not None:
            F = factor_model['factor']
            D = factor_model['diagonal']
            risk = weights.T @ (F @ F.T + np.diag(D)) @ weights
        else:
            risk = weights.T @ covariance @ weights
        return float(risk)
    
    def generate_problem_suite(self, sizes: List[int],
                               n_problems_per_size: int = 5,
                               **kwargs) -> List[Dict]:
        """
        Generate suite of test problems.
        
        Args:
            sizes: List of problem sizes (number of assets)
            n_problems_per_size: Number of problems per size
            **kwargs: Additional arguments for generate_synthetic_problem
            
        Returns:
            List of problem dictionaries
        """
        problems = []
        
        for size in sizes:
            for i in range(n_problems_per_size):
                seed = (self.seed or 42) + size * 1000 + i
                generator = ProblemGenerator(seed=seed)
                problem = generator.generate_synthetic_problem(size, **kwargs)
                problem['problem_id'] = f"synthetic_{size}_{i}"
                problems.append(problem)
        
        return problems
    
    def generate_from_market_data(self, symbols: List[str],
                                  start_date: str,
                                  end_date: str,
                                  cardinality: Optional[int] = None) -> Dict:
        """
        Generate problem from real market data.
        
        Args:
            symbols: List of stock symbols
            start_date: Start date (YYYY-MM-DD)
            end_date: End date (YYYY-MM-DD)
            cardinality: Cardinality constraint
            
        Returns:
            Problem dictionary
        """
        try:
            import yfinance as yf
        except ImportError:
            raise ImportError("yfinance required for market data generation")
        
        # Download data
        data = yf.download(symbols, start=start_date, end=end_date, progress=False)
        
        if data.empty:
            raise ValueError("No data downloaded")
        
        # Compute returns
        if 'Close' in data.columns:
            prices = data['Close']
        else:
            prices = data
        
        returns = prices.pct_change().dropna()
        
        # Estimate expected returns and covariance
        expected_returns = returns.mean().values * 252  # Annualized
        covariance = returns.cov().values * 252  # Annualized
        
        n_assets = len(symbols)
        if cardinality is None:
            cardinality = max(1, n_assets // 10)
        
        constraints = {
            'cardinality': cardinality,
            'long_only': True,
            'budget': 1.0,
            'max_weight': 0.15,
            'min_weight': 0.0
        }
        
        return {
            'n_assets': n_assets,
            'expected_returns': expected_returns.tolist(),
            'covariance': covariance.tolist(),
            'factor_model': None,
            'constraints': constraints,
            'metadata': {
                'type': 'market_data',
                'symbols': symbols,
                'start_date': start_date,
                'end_date': end_date
            }
        }
    
    def save_problems(self, problems: List[Dict], filename: str):
        """
        Save problems to file.
        
        Args:
            problems: List of problem dictionaries
            filename: Output filename
        """
        import json
        
        # Convert numpy arrays to lists for JSON serialization
        def convert_to_json(obj):
            if isinstance(obj, np.ndarray):
                return obj.tolist()
            elif isinstance(obj, dict):
                return {k: convert_to_json(v) for k, v in obj.items()}
            elif isinstance(obj, list):
                return [convert_to_json(item) for item in obj]
            else:
                return obj
        
        json_problems = convert_to_json(problems)
        
        with open(filename, 'w') as f:
            json.dump(json_problems, f, indent=2)
    
    def load_problems(self, filename: str) -> List[Dict]:
        """
        Load problems from file.
        
        Args:
            filename: Input filename
            
        Returns:
            List of problem dictionaries
        """
        import json
        
        with open(filename, 'r') as f:
            problems = json.load(f)
        
        return problems


def generate_standard_suite(output_dir: str = "benchmarks/data"):
    """
    Generate standard benchmark suite.
    
    Args:
        output_dir: Output directory for problem files
    """
    os.makedirs(output_dir, exist_ok=True)
    
    generator = ProblemGenerator(seed=42)
    
    # Small problems
    small_problems = generator.generate_problem_suite(
        sizes=[10, 20, 50],
        n_problems_per_size=5
    )
    generator.save_problems(small_problems, os.path.join(output_dir, "small_problems.json"))
    
    # Medium problems
    medium_problems = generator.generate_problem_suite(
        sizes=[100, 200, 500],
        n_problems_per_size=3
    )
    generator.save_problems(medium_problems, os.path.join(output_dir, "medium_problems.json"))
    
    # Large problems
    large_problems = generator.generate_problem_suite(
        sizes=[1000, 2000],
        n_problems_per_size=2
    )
    generator.save_problems(large_problems, os.path.join(output_dir, "large_problems.json"))
    
    print(f"Generated benchmark suite:")
    print(f"  Small: {len(small_problems)} problems")
    print(f"  Medium: {len(medium_problems)} problems")
    print(f"  Large: {len(large_problems)} problems")
    print(f"  Total: {len(small_problems) + len(medium_problems) + len(large_problems)} problems")


if __name__ == "__main__":
    generate_standard_suite()



