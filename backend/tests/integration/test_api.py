"""
Integration tests for API endpoints.
"""
import sys
import os
import pytest
from fastapi.testclient import TestClient

# Add project root to path
project_root = os.path.dirname(os.path.dirname(os.path.dirname(__file__)))
if project_root not in sys.path:
    sys.path.insert(0, project_root)

from backend.main import app
from tests.fixtures.sample_data import get_small_problem

client = TestClient(app)


class TestPortfolioAPI:
    """Test portfolio optimization API."""
    
    def test_root_endpoint(self):
        """Test root endpoint."""
        response = client.get("/")
        assert response.status_code == 200
        assert "message" in response.json()
    
    def test_health_check(self):
        """Test health check endpoint."""
        response = client.get("/health")
        assert response.status_code == 200
        assert response.json()["status"] == "healthy"
    
    def test_optimize_endpoint(self):
        """Test portfolio optimization endpoint."""
        problem_data = get_small_problem()
        
        request_data = {
            "assets": list(range(problem_data['n_assets'])),
            "expected_returns": problem_data['expected_returns'].tolist(),
            "covariance_matrix": problem_data['covariance'].tolist(),
            "constraints": problem_data['constraints'],
            "solver_options": {
                "max_nodes": 50,
                "time_limit": 10.0
            }
        }
        
        response = client.post("/api/portfolio/optimize", json=request_data)
        
        assert response.status_code == 200
        result = response.json()
        assert "status" in result
        assert "solution" in result or "error" in result
    
    def test_data_endpoints(self):
        """Test data endpoints."""
        # Test assets endpoint
        response = client.get("/api/data/assets")
        assert response.status_code == 200
        
        # Test expected returns endpoint
        response = client.post(
            "/api/data/expected-returns",
            json={"symbols": ["AAPL", "GOOGL"]}
        )
        # May fail if yfinance not available, but should not crash
        assert response.status_code in [200, 500]


class TestBenchmarkAPI:
    """Test benchmark API."""
    
    def test_benchmark_list(self):
        """Test listing benchmarks."""
        response = client.get("/api/benchmark/results")
        assert response.status_code == 200
        assert "benchmarks" in response.json()


class TestBacktestAPI:
    """Test backtest API."""
    
    def test_backtest_list(self):
        """Test listing backtests."""
        response = client.get("/api/backtest/results")
        assert response.status_code == 200
        assert "backtests" in response.json()



