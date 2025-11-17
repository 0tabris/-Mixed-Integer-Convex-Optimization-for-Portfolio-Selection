# Mixed-Integer Convex Optimization for Portfolio Selection

A comprehensive framework for formulating and solving realistic portfolio optimization problems as mixed-integer convex optimization models (MIQP/MISOCP). This project implements a custom branch-and-bound solver with advanced techniques including tight convex relaxations, strong branching rules, perspective cuts, and efficient heuristics for large-scale portfolio selection problems.

## Overview

This platform addresses the challenge of portfolio optimization with integer constraints (cardinality limits, minimum lot sizes) and continuous variables (portfolio weights), incorporating real-world frictions such as transaction costs, sector constraints, and regulatory limits. The solver is optimized for large asset universes (≥1000 assets) and includes robust optimization capabilities for handling uncertainty in returns and covariance.

## Key Features

- **Mixed-Integer Optimization**: Custom Branch-and-Bound solver for MIQP/MISOCP problems
- **Advanced Relaxations**: Tight convex relaxations with perspective cuts and valid inequalities
- **Strong Branching**: Intelligent branching rules (strong branching, pseudo-costs, most fractional)
- **Real-World Constraints**: 
  - Cardinality limits (restricting number of assets held)
  - Minimum trade lot sizes
  - Turnover constraints relative to benchmark
  - Transaction costs (fixed and proportional)
  - Sector caps and floors
  - Regulatory constraints (concentration, leverage, ESG)
- **Risk Models**: Full covariance matrix or factor model representation
- **Heuristics**: Fast approximation algorithms (rounding, local search, greedy) for feasible solutions
- **Robust Optimization**: Ellipsoidal and polyhedral uncertainty sets for returns/covariance
- **Backtesting**: Out-of-sample validation with rolling windows
- **Performance Analysis**: Portfolio stability, turnover costs, realized performance metrics
- **Benchmarking**: Comparison with commercial solvers (CPLEX, Gurobi)
- **RESTful API**: FastAPI-based backend with comprehensive endpoints
- **Web Interface**: Next.js + React frontend for interactive optimization

## Quick Start

### Prerequisites

- Python 3.9+
- Node.js 18+
- npm or yarn

### Installation

```bash
# Clone repository
git clone <repository-url>
cd project-2

# Backend
cd backend
python -m venv venv
source venv/bin/activate  # Windows: venv\Scripts\activate
pip install -r requirements.txt

# Frontend
cd ../frontend
npm install
```

### Running

```bash
# Start backend (from backend/)
python main.py

# Start frontend (from frontend/)
npm run dev
```

- Backend API: http://localhost:8000
- Frontend: http://localhost:3000
- API Docs: http://localhost:8000/docs

## Documentation

- [User Guide](docs/user_guide.md) - Usage instructions and examples
- [Developer Guide](docs/developer_guide.md) - Architecture and development
- [Technical Report](docs/technical_report.md) - Algorithm descriptions and results
- [API Documentation](docs/api_documentation.md) - Complete API reference
- [Technology Stack](docs/STACK.md) - Complete technology stack documentation with rationale and use cases

## Project Structure

```
project-2/
├── backend/                    # Backend application
│   ├── src/                    # Core solver and algorithms
│   │   ├── solver/            # Branch-and-Bound solver
│   │   │   ├── branch_bound.py      # B&B framework
│   │   │   ├── relaxation.py        # Convex relaxations
│   │   │   ├── subproblem.py        # QP subproblem solver
│   │   │   └── cache.py             # Cholesky caching
│   │   ├── heuristics/        # Heuristic algorithms
│   │   │   ├── rounding.py         # Rounding heuristics
│   │   │   ├── local_search.py     # Local search
│   │   │   └── greedy.py           # Greedy algorithms
│   │   ├── constraints/       # Constraint implementations
│   │   │   ├── transaction_costs.py
│   │   │   ├── sector.py
│   │   │   └── regulatory.py
│   │   ├── robust/            # Robust optimization
│   │   │   ├── uncertainty_sets.py
│   │   │   └── formulations.py
│   │   └── formulation/        # Problem formulation
│   │       └── builder.py
│   ├── api/                   # API endpoints
│   ├── services/              # Business logic services
│   ├── models/                # Data models
│   ├── middleware/            # Middleware components
│   ├── tests/                 # Backend test suite
│   ├── benchmarks/            # Solver benchmarking framework
│   ├── backtests/             # Out-of-sample backtesting
│   ├── examples/              # Example scripts
│   └── main.py               # FastAPI application entry point
├── frontend/                   # Frontend application
│   ├── src/                   # Source code
│   │   ├── pages/            # Next.js pages
│   │   ├── components/       # React components
│   │   ├── services/         # API services
│   │   ├── context/          # React Context
│   │   ├── hooks/            # Custom hooks
│   │   └── __tests__/        # Frontend tests
│   └── package.json          # Dependencies
├── docs/                      # Documentation
└── README.md                  # Project overview
```

## Use Cases

### 1. Institutional Portfolio Management
- **Cardinality-Constrained Portfolios**: Limit the number of holdings for easier management and lower transaction costs
- **Sector Diversification**: Enforce sector caps and floors to maintain balanced exposure
- **Regulatory Compliance**: Implement concentration limits, leverage constraints, and ESG requirements
- **Benchmark Tracking**: Minimize tracking error while maintaining active positions

### 2. Quantitative Investment Strategies
- **Factor Model Optimization**: Use factor models for efficient risk representation in large universes
- **Robust Portfolio Construction**: Handle parameter uncertainty with ellipsoidal/polyhedral uncertainty sets
- **Transaction Cost Optimization**: Balance expected returns against fixed and proportional transaction costs
- **Turnover Management**: Control portfolio turnover relative to benchmark

### 3. Risk Management
- **Worst-Case Optimization**: Robust portfolios that perform well under adverse scenarios
- **Stress Testing**: Evaluate portfolio performance under uncertainty
- **Risk Budgeting**: Allocate risk across sectors, factors, or asset classes

### 4. Research and Development
- **Algorithm Benchmarking**: Compare custom solver against commercial solvers (CPLEX, Gurobi)
- **Backtesting**: Out-of-sample validation with rolling windows
- **Performance Analysis**: Assess portfolio stability, turnover, and realized returns

## Example Usage

### Basic Portfolio Optimization

```python
from backend.services.solver_service import SolverService
import numpy as np

service = SolverService()
result = service.solve(
    assets=[0, 1, 2, 3, 4],
    expected_returns=np.array([0.10, 0.12, 0.08, 0.15, 0.09]),
    covariance_matrix=np.eye(5) * 0.01,
    constraints={
        'cardinality': 3,  # Maximum 3 assets
        'long_only': True,
        'max_weight': 0.5,  # Maximum 50% per asset
        'transaction_costs': {
            'fixed_cost': 0.001,
            'proportional_cost': 0.001
        }
    }
)

print(f"Status: {result['status']}")
print(f"Solution: {result['solution']}")
print(f"Objective Value: {result.get('objective_value')}")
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

result = robust_service.solve_robust(problem_data, robust_config)
```

### Backtesting

```python
from backtests.engine import BacktestEngine
from backtests.metrics import PerformanceMetrics

engine = BacktestEngine()
result = engine.run_backtest(
    symbols=['AAPL', 'GOOGL', 'MSFT', 'AMZN'],
    start_date='2020-01-01',
    end_date='2023-12-31',
    in_sample_days=252,
    out_of_sample_days=63,
    benchmark_symbol='^GSPC'
)

metrics = PerformanceMetrics.compute_all_metrics(result)
print(f"Sharpe Ratio: {metrics['return_metrics']['sharpe_ratio']}")
print(f"Max Drawdown: {metrics['risk_metrics']['max_drawdown']['max_drawdown']}")
```

### API Usage

```bash
curl -X POST "http://localhost:8000/api/portfolio/optimize" \
  -H "Content-Type: application/json" \
  -d '{
    "assets": [0, 1, 2],
    "expected_returns": [0.10, 0.12, 0.08],
    "covariance_matrix": [[0.01, 0.0, 0.0], [0.0, 0.01, 0.0], [0.0, 0.0, 0.01]],
    "constraints": {
      "cardinality": 3,
      "long_only": true,
      "transaction_costs": {
        "proportional_cost": 0.001
      }
    }
  }'
```

## Testing

```bash
# Backend tests
pytest

# Frontend tests
cd frontend && npm test
```

## Contributing

See [Developer Guide](docs/developer_guide.md) for contribution guidelines.

## License

[Your License Here]

## Algorithm Highlights

### Branch-and-Bound Framework
- **Node Selection**: Best-first search with depth-first fallback
- **Branching Rules**: Strong branching, pseudo-costs, most fractional
- **Pruning**: Infeasibility, bound-based, integer solutions
- **Relaxations**: Continuous relaxation with perspective cuts

### Convex Relaxations
- **Perspective Cuts**: Strengthen relaxation of quadratic terms
- **Bound Tightening**: Forward/backward bound propagation
- **Valid Inequalities**: Additional cuts to improve lower bounds

### Heuristics
- **Rounding**: Simple and iterative rounding with constraint repair
- **Local Search**: Swap, 2-Opt, 3-Opt neighborhood search
- **Greedy**: Greedy selection with constraint satisfaction

### Performance Optimizations
- **Cholesky Caching**: Cache and update factorizations
- **Sparse Matrices**: Efficient handling of large problems
- **Factor Models**: Woodbury matrix identity for efficiency
- **Problem Decomposition**: Break large problems into subproblems

## Performance Benchmarks

The solver has been benchmarked against commercial solvers (CPLEX, Gurobi) on various problem sizes:

- **Small problems (10-50 assets)**: Optimal solutions in seconds
- **Medium problems (100-500 assets)**: Near-optimal solutions with small gaps
- **Large problems (1000+ assets)**: Feasible solutions with heuristics

See [Technical Report](docs/technical_report.md) for detailed performance analysis.

## Theoretical Foundations

This implementation is based on:
- **Convex Optimization** (Boyd & Vandenberghe)
- **Linear and Nonlinear Programming** (Luenberger & Ye)
- **Cardinality-Constrained Portfolio Optimization** (Bienstock, 1996)
- **Robust Optimization** (Ben-Tal, El Ghaoui & Nemirovski)

## Acknowledgments

- FastAPI for the web framework
- Next.js for the frontend framework
- CVXPY for convex optimization modeling
- yfinance for market data
- Academic literature on mixed-integer portfolio optimization
