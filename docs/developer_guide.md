# Developer Guide

## Architecture and Development

A comprehensive guide for developers contributing to the Mixed-Integer Convex Optimization for Portfolio Selection platform. This guide covers the architecture, code structure, development setup, and contribution guidelines for the custom branch-and-bound solver and optimization framework.

## Table of Contents

1. [Architecture Overview](#architecture-overview)
2. [Code Structure](#code-structure)
3. [Development Setup](#development-setup)
4. [Testing Guide](#testing-guide)
5. [Contributing Guidelines](#contributing-guidelines)

## Architecture Overview

### System Architecture

```
┌─────────────┐
│   Frontend  │  Next.js + React + TypeScript
│  (Next.js)  │
└──────┬──────┘
       │ HTTP/REST
┌──────▼──────┐
│   Backend   │  FastAPI + Python
│   (FastAPI) │
└──────┬──────┘
       │
┌──────▼──────┐
│ Core Solver │  MIQP/MISOCP Solver
│   (B&B)     │
└─────────────┘
```

### Component Overview

1. **Frontend**: React-based UI for portfolio optimization
2. **Backend API**: FastAPI REST API
3. **Core Solver**: Branch-and-Bound MIQP/MISOCP solver
4. **Heuristics**: Fast approximation algorithms
5. **Constraints**: Real-world portfolio constraints
6. **Backtesting**: Out-of-sample validation framework

## Code Structure

### Backend Structure

```
backend/
├── main.py                 # FastAPI application entry point
├── config.py              # Configuration settings
├── api/                    # API endpoints
│   ├── portfolio.py       # Portfolio optimization endpoints
│   ├── data.py            # Market data endpoints
│   ├── benchmark.py       # Benchmarking endpoints
│   └── backtest.py        # Backtesting endpoints
├── services/               # Business logic
│   ├── solver_service.py  # Solver orchestration
│   ├── heuristic_service.py
│   └── robust_service.py
└── middleware/             # Middleware
    ├── cors.py
    ├── error_handler.py
    └── logging.py

src/
├── solver/                 # Core solver
│   ├── branch_bound.py    # B&B algorithm
│   ├── relaxation.py     # Convex relaxation
│   └── subproblem.py      # QP subproblem solver
├── heuristics/            # Heuristic algorithms
│   ├── rounding.py
│   ├── local_search.py
│   └── greedy.py
├── constraints/            # Constraint implementations
│   ├── transaction_costs.py
│   ├── sector.py
│   └── regulatory.py
├── formulation/            # Problem formulation
│   └── builder.py
├── robust/                 # Robust optimization
│   ├── uncertainty_sets.py
│   └── formulations.py
└── utils/                  # Utilities
    ├── sparse_utils.py
    └── profiling.py
```

### Frontend Structure

```
frontend/
├── src/
│   ├── pages/              # Next.js pages
│   │   ├── index.tsx
│   │   ├── optimize.tsx
│   │   └── results.tsx
│   ├── components/         # React components
│   │   ├── forms/         # Form components
│   │   ├── display/       # Display components
│   │   ├── charts/        # Chart components
│   │   └── status/        # Status components
│   ├── services/          # API services
│   │   ├── api.ts
│   │   └── portfolioService.ts
│   ├── context/           # React Context
│   │   ├── PortfolioContext.tsx
│   │   └── SolverContext.tsx
│   ├── hooks/             # Custom hooks
│   │   └── usePortfolioOptimization.ts
│   └── utils/             # Utilities
│       └── constants.ts
```

## Development Setup

### Prerequisites

- Python 3.9+
- Node.js 18+
- Git

### Initial Setup

```bash
# Clone repository
git clone <repository-url>
cd project-2

# Backend setup
cd backend
python -m venv venv
source venv/bin/activate
pip install -r requirements.txt

# Frontend setup
cd ../frontend
npm install
```

### Development Workflow

1. **Create feature branch**
   ```bash
   git checkout -b feature/your-feature-name
   ```

2. **Make changes**
   - Follow code style guidelines
   - Write tests for new features
   - Update documentation

3. **Run tests**
   ```bash
   # Backend
   pytest
   
   # Frontend
   cd frontend && npm test
   ```

4. **Commit changes**
   ```bash
   git add .
   git commit -m "Description of changes"
   ```

5. **Push and create PR**
   ```bash
   git push origin feature/your-feature-name
   ```

### Code Style

#### Python

- Follow PEP 8
- Use type hints
- Write docstrings (Google style)
- Maximum line length: 100 characters

```python
def solve_problem(
    assets: List[int],
    expected_returns: np.ndarray,
    constraints: Dict[str, Any]
) -> Dict[str, Any]:
    """
    Solve portfolio optimization problem.
    
    Args:
        assets: List of asset indices
        expected_returns: Expected return vector
        constraints: Constraint dictionary
        
    Returns:
        Solution dictionary with status and weights
    """
    pass
```

#### TypeScript

- Follow ESLint rules
- Use TypeScript strict mode
- Write JSDoc comments
- Use functional components with hooks

```typescript
/**
 * Optimize portfolio weights.
 * 
 * @param assets - List of asset indices
 * @param expectedReturns - Expected return vector
 * @param constraints - Constraint configuration
 * @returns Promise resolving to optimization result
 */
async function optimizePortfolio(
  assets: number[],
  expectedReturns: number[],
  constraints: ConstraintConfig
): Promise<OptimizationResult> {
  // Implementation
}
```

## Testing Guide

### Running Tests

#### Backend Tests

```bash
# All tests
pytest

# Specific test file
pytest tests/backend/test_solver.py

# With coverage
pytest --cov=src --cov=backend --cov-report=html

# Specific markers
pytest -m unit
pytest -m integration
```

#### Frontend Tests

```bash
cd frontend

# All tests
npm test

# Watch mode
npm run test:watch

# Coverage
npm run test:coverage
```

### Writing Tests

#### Backend Test Example

```python
import pytest
from src.solver.branch_bound import BranchAndBound

def test_solver_small_problem():
    """Test solving a small problem."""
    problem_data = get_small_problem()
    solver = BranchAndBound(problem_data)
    result = solver.solve()
    
    assert result['status'] == 'optimal'
    assert 'solution' in result
```

#### Frontend Test Example

```typescript
import { render, screen } from '@testing-library/react';
import { Button } from '@/components/ui/Button';

describe('Button', () => {
  it('renders button with text', () => {
    render(<Button>Click me</Button>);
    expect(screen.getByText('Click me')).toBeInTheDocument();
  });
});
```

## Contributing Guidelines

### Pull Request Process

1. **Fork the repository**
2. **Create feature branch**
3. **Make changes**
   - Write tests
   - Update documentation
   - Follow code style
4. **Submit pull request**
   - Clear description
   - Reference issues
   - Include tests

### Code Review Checklist

- [ ] Code follows style guidelines
- [ ] Tests pass
- [ ] Documentation updated
- [ ] No breaking changes (or documented)
- [ ] Performance considered

### Commit Messages

Use clear, descriptive commit messages:

```
feat: Add robust optimization support
fix: Resolve solver timeout issue
docs: Update API documentation
test: Add integration tests for API
refactor: Simplify constraint handling
```

### Issue Reporting

When reporting issues, include:

1. **Description**: Clear problem description
2. **Steps to reproduce**: Detailed steps
3. **Expected behavior**: What should happen
4. **Actual behavior**: What actually happens
5. **Environment**: OS, Python/Node versions
6. **Logs**: Relevant error messages

## Architecture Decisions

### Why Branch-and-Bound?

- Exact solution for MIQP/MISOCP
- Flexible constraint handling
- Proven algorithm

### Why FastAPI?

- Fast performance
- Automatic API documentation
- Type validation with Pydantic
- Async support

### Why Next.js?

- Server-side rendering
- TypeScript support
- Good developer experience
- Production-ready

## Performance Considerations

### Backend

- Use sparse matrices for large problems
- Cache Cholesky factorizations
- Profile with `cProfile`
- Monitor memory usage

### Frontend

- Code splitting
- Lazy loading
- Optimize re-renders
- Use React.memo where appropriate

## Security

- Input validation on all endpoints
- CORS configuration
- Error handling (no sensitive data)
- Rate limiting (consider for production)

## Deployment

### Backend Deployment

```bash
# Production server
uvicorn main:app --host 0.0.0.0 --port 8000 --workers 4
```

### Frontend Deployment

```bash
# Build
npm run build

# Start
npm start
```

## Resources

- [FastAPI Documentation](https://fastapi.tiangolo.com/)
- [Next.js Documentation](https://nextjs.org/docs)
- [React Testing Library](https://testing-library.com/react)
- [Pytest Documentation](https://docs.pytest.org/)

