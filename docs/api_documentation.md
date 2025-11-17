# API Documentation

## Mixed-Integer Convex Optimization Portfolio API

Complete API reference for the portfolio optimization platform that solves mixed-integer convex optimization problems (MIQP/MISOCP) with advanced branch-and-bound techniques and real-world constraints.

## Base URL

```
http://localhost:8000
```

## Authentication

Currently, the API does not require authentication. For production, implement authentication middleware.

## Endpoints

### Portfolio Optimization

#### POST `/api/portfolio/optimize`

Optimize portfolio weights.

**Request Body:**
```json
{
  "assets": [0, 1, 2, 3, 4],
  "expected_returns": [0.10, 0.12, 0.08, 0.15, 0.09],
  "covariance_matrix": [[0.01, 0.0, ...], ...],
  "constraints": {
    "cardinality": 3,
    "long_only": true,
    "max_weight": 0.5
  },
  "solver_options": {
    "max_nodes": 1000,
    "time_limit": 300.0,
    "mip_gap": 0.01
  }
}
```

**Response:**
```json
{
  "status": "optimal",
  "solution": [0.2, 0.3, 0.0, 0.5, 0.0],
  "objective_value": 0.045,
  "statistics": {
    "nodes_explored": 150,
    "solution_time": 2.5
  }
}
```

**Status Codes:**
- `200`: Success
- `400`: Bad request
- `500`: Server error

### Market Data

#### GET `/api/data/assets`

Get available assets.

**Response:**
```json
{
  "assets": [
    {"id": 0, "symbol": "AAPL", "name": "Apple Inc."},
    {"id": 1, "symbol": "GOOGL", "name": "Alphabet Inc."}
  ]
}
```

#### POST `/api/data/expected-returns`

Get expected returns for symbols.

**Request Body:**
```json
{
  "symbols": ["AAPL", "GOOGL", "MSFT"],
  "method": "sample"
}
```

**Response:**
```json
{
  "expected_returns": [0.10, 0.12, 0.08],
  "period": "annual"
}
```

#### POST `/api/data/covariance`

Get covariance matrix.

**Request Body:**
```json
{
  "symbols": ["AAPL", "GOOGL", "MSFT"],
  "method": "sample"
}
```

**Response:**
```json
{
  "covariance_matrix": [[0.01, 0.0, 0.0], [0.0, 0.01, 0.0], [0.0, 0.0, 0.01]]
}
```

### Benchmarking

#### POST `/api/benchmark/run`

Run benchmark on a problem.

**Request Body:**
```json
{
  "problem": {
    "n_assets": 10,
    "expected_returns": [...],
    "covariance": [...]
  },
  "solvers": ["custom", "gurobi"],
  "solver_options": {}
}
```

**Response:**
```json
{
  "benchmark_id": "uuid",
  "status": "running",
  "solvers": ["custom", "gurobi"]
}
```

#### GET `/api/benchmark/results/{benchmark_id}`

Get benchmark results.

**Response:**
```json
{
  "benchmark_id": "uuid",
  "status": "completed",
  "results": {
    "custom": {
      "status": "optimal",
      "solution_time": 2.5,
      "objective_value": 0.045
    },
    "gurobi": {
      "status": "optimal",
      "solution_time": 1.8,
      "objective_value": 0.045
    }
  },
  "summary": {
    "fastest": "gurobi",
    "best_objective": "custom"
  }
}
```

### Backtesting

#### POST `/api/backtest/run`

Run backtest.

**Request Body:**
```json
{
  "symbols": ["AAPL", "GOOGL", "MSFT"],
  "start_date": "2020-01-01",
  "end_date": "2023-12-31",
  "in_sample_days": 252,
  "out_of_sample_days": 63,
  "constraints": {
    "cardinality": 5
  },
  "benchmark_symbol": "^GSPC"
}
```

**Response:**
```json
{
  "backtest_id": "uuid",
  "status": "running"
}
```

#### GET `/api/backtest/results/{backtest_id}`

Get backtest results.

**Response:**
```json
{
  "backtest_id": "uuid",
  "status": "completed",
  "result": {
    "portfolio_returns": {...},
    "benchmark_returns": {...}
  },
  "metrics": {
    "return_metrics": {
      "annualized_return": 0.12,
      "sharpe_ratio": 1.5
    },
    "risk_metrics": {
      "volatility": 0.15,
      "max_drawdown": -0.18
    }
  }
}
```

## Error Responses

### Standard Error Format

```json
{
  "detail": "Error message",
  "status_code": 400
}
```

### Common Error Codes

- `400`: Bad Request - Invalid input
- `404`: Not Found - Resource not found
- `422`: Unprocessable Entity - Validation error
- `500`: Internal Server Error - Server error

## Rate Limiting

Currently no rate limiting. For production, implement rate limiting middleware.

## Interactive Documentation

- **Swagger UI**: `http://localhost:8000/docs`
- **ReDoc**: `http://localhost:8000/redoc`

## Examples

### Python Example

```python
import requests

url = "http://localhost:8000/api/portfolio/optimize"
data = {
    "assets": [0, 1, 2],
    "expected_returns": [0.10, 0.12, 0.08],
    "covariance_matrix": [[0.01, 0.0, 0.0], [0.0, 0.01, 0.0], [0.0, 0.0, 0.01]],
    "constraints": {"cardinality": 3}
}

response = requests.post(url, json=data)
result = response.json()
```

### JavaScript Example

```javascript
const response = await fetch('http://localhost:8000/api/portfolio/optimize', {
  method: 'POST',
  headers: { 'Content-Type': 'application/json' },
  body: JSON.stringify({
    assets: [0, 1, 2],
    expected_returns: [0.10, 0.12, 0.08],
    covariance_matrix: [[0.01, 0.0, 0.0], [0.0, 0.01, 0.0], [0.0, 0.0, 0.01]],
    constraints: { cardinality: 3 }
  })
});

const result = await response.json();
```

