# User Guide

## Mixed-Integer Convex Optimization for Portfolio Selection

A comprehensive guide for using the portfolio optimization platform that formulates realistic portfolio problems as mixed-integer convex optimization models (MIQP/MISOCP) with advanced solver techniques and real-world constraints.

## Table of Contents

1. [Installation](#installation)
2. [Quick Start](#quick-start)
3. [Usage Examples](#usage-examples)
4. [Configuration](#configuration)
5. [Troubleshooting](#troubleshooting)

## Installation

### Prerequisites

- Python 3.9 or higher
- Node.js 18 or higher
- npm or yarn

### Backend Installation

```bash
# Navigate to backend directory
cd backend

# Create virtual environment (recommended)
python -m venv venv
source venv/bin/activate  # On Windows: venv\Scripts\activate

# Install dependencies
pip install -r requirements.txt
```

### Frontend Installation

```bash
# Navigate to frontend directory
cd frontend

# Install dependencies
npm install
```

## Quick Start

### Starting the Backend

```bash
cd backend
python main.py
```

The API will be available at `http://localhost:8000`

### Starting the Frontend

```bash
cd frontend
npm run dev
```

The frontend will be available at `http://localhost:3000`

### Accessing Documentation

- **API Documentation**: `http://localhost:8000/docs` (Swagger UI)
- **ReDoc**: `http://localhost:8000/redoc`

## Usage Examples

### Basic Portfolio Optimization

#### Using the API

```bash
curl -X POST "http://localhost:8000/api/portfolio/optimize" \
  -H "Content-Type: application/json" \
  -d '{
    "assets": [0, 1, 2, 3, 4],
    "expected_returns": [0.10, 0.12, 0.08, 0.15, 0.09],
    "covariance_matrix": [[0.01, 0.0, 0.0, 0.0, 0.0],
                          [0.0, 0.01, 0.0, 0.0, 0.0],
                          [0.0, 0.0, 0.01, 0.0, 0.0],
                          [0.0, 0.0, 0.0, 0.01, 0.0],
                          [0.0, 0.0, 0.0, 0.0, 0.01]],
    "constraints": {
      "cardinality": 3,
      "long_only": true,
      "max_weight": 0.5
    }
  }'
```

#### Using Python

```python
from backend.services.solver_service import SolverService
import numpy as np

service = SolverService()

result = service.solve(
    assets=[0, 1, 2, 3, 4],
    expected_returns=np.array([0.10, 0.12, 0.08, 0.15, 0.09]),
    covariance_matrix=np.array([
        [0.01, 0.0, 0.0, 0.0, 0.0],
        [0.0, 0.01, 0.0, 0.0, 0.0],
        [0.0, 0.0, 0.01, 0.0, 0.0],
        [0.0, 0.0, 0.0, 0.01, 0.0],
        [0.0, 0.0, 0.0, 0.0, 0.01]
    ]),
    constraints={
        'cardinality': 3,
        'long_only': True,
        'max_weight': 0.5
    }
)

print(f"Status: {result['status']}")
print(f"Solution: {result['solution']}")
```

### Using Constraints

#### Cardinality Constraint

Limit the number of assets in the portfolio:

```python
constraints = {
    'cardinality': 5  # Maximum 5 assets
}
```

#### Sector Constraints

```python
constraints = {
    'sector': {
        'sector_mapping': {
            'technology': [0, 1, 2],
            'finance': [3, 4, 5]
        },
        'sector_caps': {
            'technology': 0.6,  # Max 60% in tech
            'finance': 0.4       # Max 40% in finance
        }
    }
}
```

#### Transaction Costs

```python
constraints = {
    'transaction_costs': {
        'fixed_cost': 0.001,      # 0.1% fixed cost
        'proportional_cost': 0.001  # 0.1% proportional cost
    }
}
```

### Robust Optimization

```python
from backend.services.robust_service import RobustService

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

result = robust_service.solve_robust(
    problem_data=problem_data,
    robust_config=robust_config
)
```

### Backtesting

```python
from backtests.engine import BacktestEngine

engine = BacktestEngine()

result = engine.run_backtest(
    symbols=['AAPL', 'GOOGL', 'MSFT', 'AMZN'],
    start_date='2020-01-01',
    end_date='2023-12-31',
    in_sample_days=252,  # 1 year
    out_of_sample_days=63,  # ~3 months
    benchmark_symbol='^GSPC'  # S&P 500
)

# Compute metrics
from backtests.metrics import PerformanceMetrics
metrics = PerformanceMetrics.compute_all_metrics(result)
```

## Configuration

### Backend Configuration

Edit `backend/config.py`:

```python
class Settings(BaseSettings):
    API_HOST: str = "0.0.0.0"
    API_PORT: int = 8000
    CORS_ORIGINS: List[str] = ["http://localhost:3000"]
    
    # Solver settings
    SOLVER_MAX_NODES: int = 1000
    SOLVER_TIME_LIMIT: float = 300.0
    SOLVER_MIP_GAP: float = 0.01
```

### Environment Variables

Create `.env` file:

```env
API_HOST=0.0.0.0
API_PORT=8000
CORS_ORIGINS=http://localhost:3000
SOLVER_MAX_NODES=1000
SOLVER_TIME_LIMIT=300.0
```

### Frontend Configuration

Edit `frontend/src/utils/constants.ts`:

```typescript
export const API_BASE_URL = process.env.NEXT_PUBLIC_API_URL || 'http://localhost:8000';
```

## Troubleshooting

### Common Issues

#### Backend won't start

**Issue**: Port already in use
```bash
# Solution: Change port in config.py or use different port
uvicorn main:app --port 8001
```

#### Import errors

**Issue**: Module not found
```bash
# Solution: Ensure you're in the correct directory and virtual environment is activated
pip install -r requirements.txt
```

#### Frontend build errors

**Issue**: TypeScript errors
```bash
# Solution: Check types and install missing dependencies
npm install
npm run build
```

#### Solver timeout

**Issue**: Large problems take too long
```bash
# Solution: Adjust solver options
solver_options = {
    'max_nodes': 500,
    'time_limit': 600.0,
    'mip_gap': 0.05
}
```

### Getting Help

- Check the [Developer Guide](developer_guide.md) for technical details
- Review [API Documentation](api_documentation.md) for endpoint details
- See [Examples](../examples/) for code samples

## Next Steps

1. Explore the [API Documentation](api_documentation.md)
2. Review [Example Scripts](../examples/)
3. Read the [Technical Report](technical_report.md) for algorithm details


