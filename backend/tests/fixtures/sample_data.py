"""
Test fixtures and sample data.
"""
import numpy as np
from typing import Dict


def get_small_problem() -> Dict:
    """
    Get a small test problem (5 assets).
    
    Returns:
        Problem dictionary
    """
    n = 5
    
    # Expected returns
    expected_returns = np.array([0.10, 0.12, 0.08, 0.15, 0.09])
    
    # Covariance matrix (positive definite)
    np.random.seed(42)
    A = np.random.randn(n, n)
    covariance = A @ A.T * 0.01 + np.eye(n) * 0.01
    
    return {
        'n_assets': n,
        'expected_returns': expected_returns,
        'covariance': covariance,
        'constraints': {
            'cardinality': 3,
            'long_only': True,
            'budget': 1.0,
            'max_weight': 0.5
        }
    }


def get_medium_problem() -> Dict:
    """
    Get a medium test problem (20 assets).
    
    Returns:
        Problem dictionary
    """
    n = 20
    
    # Expected returns
    np.random.seed(42)
    expected_returns = np.random.uniform(0.05, 0.15, n)
    
    # Covariance matrix
    A = np.random.randn(n, n)
    covariance = A @ A.T * 0.01 + np.eye(n) * 0.01
    
    return {
        'n_assets': n,
        'expected_returns': expected_returns,
        'covariance': covariance,
        'constraints': {
            'cardinality': 10,
            'long_only': True,
            'budget': 1.0,
            'max_weight': 0.2
        }
    }


def get_factor_model_problem() -> Dict:
    """
    Get a problem with factor model structure.
    
    Returns:
        Problem dictionary with factor model
    """
    n = 10
    k = 3  # 3 factors
    
    # Factor loadings
    np.random.seed(42)
    factor_loadings = np.random.randn(n, k) * 0.1
    factor_cov = np.eye(k)
    specific_risk = np.random.uniform(0.01, 0.05, n)
    
    factor_model = {
        'factor': factor_loadings,
        'factor_covariance': factor_cov,
        'diagonal': specific_risk
    }
    
    # Expected returns
    expected_returns = np.random.uniform(0.05, 0.15, n)
    
    return {
        'n_assets': n,
        'expected_returns': expected_returns,
        'covariance': None,
        'factor_model': factor_model,
        'constraints': {
            'cardinality': 5,
            'long_only': True,
            'budget': 1.0
        }
    }


def get_known_solution_problem() -> Dict:
    """
    Get a problem with known optimal solution.
    
    Returns:
        Problem dictionary with known solution
    """
    problem = get_small_problem()
    
    # Known solution: select top 3 assets by Sharpe ratio
    expected_returns = problem['expected_returns']
    variances = np.diag(problem['covariance'])
    sharpe_ratios = expected_returns / np.sqrt(variances)
    top_indices = np.argsort(-sharpe_ratios)[:3]
    
    known_weights = np.zeros(problem['n_assets'])
    known_weights[top_indices] = 1.0 / 3
    
    problem['known_solution'] = {
        'weights': known_weights,
        'indices': top_indices.tolist()
    }
    
    return problem



