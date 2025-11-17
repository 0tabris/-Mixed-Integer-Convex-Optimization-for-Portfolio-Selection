# Project Organization

## Directory Structure

The project has been consolidated into two main directories: `backend/` and `frontend/`.

## Backend Structure

All backend-related code, including the core solver, API, services, tests, benchmarks, backtests, and examples, are located in the `backend/` directory:

```
backend/
├── src/                    # Core solver and algorithms
│   ├── solver/            # Branch-and-Bound solver
│   ├── heuristics/        # Heuristic algorithms
│   ├── constraints/       # Constraint implementations
│   ├── robust/            # Robust optimization
│   ├── formulation/       # Problem formulation
│   └── utils/             # Utility functions
├── api/                   # FastAPI endpoints
├── services/              # Business logic services
├── models/                # Pydantic data models
├── middleware/            # Middleware (CORS, auth, security)
├── tests/                 # Test suite
│   ├── backend/          # Unit tests
│   ├── integration/      # Integration tests
│   └── fixtures/         # Test fixtures
├── benchmarks/            # Benchmarking framework
├── backtests/             # Backtesting framework
├── examples/              # Example scripts
├── config.py             # Configuration
├── main.py               # FastAPI application
└── requirements.txt      # Python dependencies
```

## Frontend Structure

All frontend-related code is located in the `frontend/` directory:

```
frontend/
├── src/
│   ├── pages/            # Next.js pages
│   ├── components/      # React components
│   │   ├── forms/      # Form components
│   │   ├── display/    # Display components
│   │   ├── charts/     # Chart components
│   │   └── status/     # Status components
│   ├── services/        # API services
│   ├── context/         # React Context
│   ├── hooks/           # Custom hooks
│   ├── utils/           # Utility functions
│   └── __tests__/       # Frontend tests
├── public/              # Static assets
├── package.json         # Dependencies
└── next.config.js       # Next.js configuration
```

## Documentation

All documentation is in the `docs/` directory:

```
docs/
├── user_guide.md
├── developer_guide.md
├── technical_report.md
├── api_documentation.md
└── [implementation summaries]
```

## Import Paths

### Backend Imports

After consolidation, backend imports should use:

```python
# Core solver modules
from backend.src.solver.branch_bound import BranchAndBound
from backend.src.heuristics.rounding import SimpleRounding

# Services
from backend.services.solver_service import SolverService

# API models
from backend.models.portfolio_request import PortfolioOptimizationRequest
```

### Frontend Imports

Frontend imports use Next.js path aliases:

```typescript
// Components
import { Button } from '@/components/ui/Button'

// Services
import { portfolioService } from '@/services/portfolioService'

// Context
import { PortfolioProvider } from '@/context/PortfolioContext'
```

## Benefits of Consolidation

1. **Clear Separation**: Backend and frontend are clearly separated
2. **Easier Navigation**: All related code is in one place
3. **Simplified Deployment**: Each directory can be deployed independently
4. **Better Organization**: Logical grouping of functionality
5. **Reduced Complexity**: Fewer top-level directories

## Migration Notes

- All `src/` imports have been updated to `backend.src.`
- Test files have been moved to `backend/tests/`
- Examples, benchmarks, and backtests are now in `backend/`
- Documentation remains at the root level in `docs/`

