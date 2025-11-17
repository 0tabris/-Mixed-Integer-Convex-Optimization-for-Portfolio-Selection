# Project Structure

This document outlines the complete folder structure for the Mixed-Integer Convex Optimization Portfolio Selection project.

## Directory Structure

```
project/
├── backend/                    # Python backend application
│   ├── api/                   # REST API endpoints
│   │   ├── portfolio.py      # Portfolio optimization endpoints
│   │   ├── data.py           # Market data endpoints
│   │   ├── benchmark.py      # Benchmarking endpoints
│   │   └── backtest.py       # Backtesting endpoints
│   ├── services/             # Business logic services
│   │   ├── solver_service.py
│   │   ├── heuristic_service.py
│   │   └── robust_service.py
│   ├── models/               # Data models (Pydantic)
│   │   ├── portfolio_request.py
│   │   └── portfolio_response.py
│   ├── middleware/           # Middleware components
│   │   ├── cors.py
│   │   ├── error_handler.py
│   │   └── logging.py
│   ├── main.py              # FastAPI/Flask application
│   ├── config.py            # Configuration
│   └── requirements.txt     # Python dependencies
│
├── frontend/                 # React/Next.js frontend
│   ├── src/
│   │   ├── components/      # React components
│   │   │   ├── forms/      # Form components
│   │   │   ├── display/    # Display components
│   │   │   ├── charts/     # Chart components
│   │   │   ├── layout/     # Layout components
│   │   │   └── status/     # Status components
│   │   ├── pages/          # Page components
│   │   ├── services/        # API client services
│   │   ├── utils/          # Utility functions
│   │   ├── styles/         # CSS/styling
│   │   ├── types/          # TypeScript types
│   │   ├── hooks/          # Custom React hooks
│   │   └── context/        # React context providers
│   ├── public/             # Static assets
│   ├── package.json        # Node dependencies
│   └── next.config.js      # Build configuration
│
├── src/                     # Core solver implementation
│   ├── formulation/        # Problem formulations
│   │   ├── portfolio_problem.py
│   │   ├── risk_models.py
│   │   ├── constraint_types.py
│   │   └── builder.py
│   ├── solver/            # Branch-and-bound solver
│   │   ├── branch_bound.py
│   │   ├── relaxation.py
│   │   ├── subproblem.py
│   │   └── cache.py
│   ├── heuristics/        # Heuristic methods
│   │   ├── rounding.py
│   │   ├── local_search.py
│   │   ├── greedy.py
│   │   └── repair.py
│   ├── constraints/       # Constraint implementations
│   │   ├── transaction_costs.py
│   │   ├── sector.py
│   │   ├── regulatory.py
│   │   └── handler.py
│   ├── robust/           # Robust optimization
│   │   ├── uncertainty_sets.py
│   │   ├── formulations.py
│   │   └── solver.py
│   └── utils/            # Utility functions
│       ├── validation.py
│       ├── sparse_utils.py
│       ├── memory.py
│       └── profiling.py
│
├── data/                  # Market data storage
│
├── tests/                 # Test suite
│   ├── backend/          # Backend unit tests
│   ├── integration/      # Integration tests
│   └── fixtures/         # Test data
│
├── examples/              # Example scripts
│   ├── simple_optimization.py
│   ├── full_constraints.py
│   ├── backtesting_example.py
│   └── robust_example.py
│
├── benchmarks/           # Benchmarking framework
│   ├── generate_problems.py
│   ├── commercial_solvers.py
│   ├── runner.py
│   └── visualize.py
│
├── backtests/            # Backtesting framework
│   ├── engine.py
│   ├── metrics.py
│   ├── stability.py
│   ├── data.py
│   └── visualize.py
│
├── docs/                 # Documentation
│   ├── user_guide.md
│   ├── developer_guide.md
│   ├── technical_report.md
│   └── api_documentation.md
│
├── DEVELOPMENT_PLAN.md   # Overall development plan
├── PROJECT_STRUCTURE.md  # This file
└── README.md            # Main project README
```

## Key Directories

### Backend (`backend/`)
- **api/**: REST API endpoints for portfolio optimization
- **services/**: Business logic and solver orchestration
- **models/**: Data models using Pydantic
- **middleware/**: CORS, error handling, logging

### Frontend (`frontend/`)
- **src/components/**: Reusable React components
- **src/pages/**: Page components
- **src/services/**: API client services
- **src/context/**: State management

### Core Solver (`src/`)
- **formulation/**: Problem formulation classes
- **solver/**: Branch-and-bound implementation
- **heuristics/**: Heuristic methods
- **constraints/**: Constraint implementations
- **robust/**: Robust optimization

### Supporting Directories
- **data/**: Market data storage
- **tests/**: Test suite
- **examples/**: Example scripts
- **benchmarks/**: Benchmarking tools
- **backtests/**: Backtesting framework
- **docs/**: Documentation

## Development Workflow

1. Backend and frontend can be developed in parallel after initial setup
2. Tests should be written alongside code
3. Documentation should be updated continuously

## File Naming Conventions

- Python files: `snake_case.py`
- React components: `PascalCase.tsx` or `PascalCase.jsx`
- Configuration files: `lowercase.config.js` or `lowercase.json`
- Documentation: `lowercase.md`



