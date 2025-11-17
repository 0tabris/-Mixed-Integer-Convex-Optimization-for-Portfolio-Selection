# Examples

Example scripts demonstrating various features of the Mixed-Integer Convex Optimization for Portfolio Selection platform. These examples showcase the custom branch-and-bound solver, real-world constraints, robust optimization, and backtesting capabilities.

## Examples

### 1. Simple Optimization (`simple_optimization.py`)

Basic portfolio optimization with cardinality and long-only constraints.

```bash
python examples/simple_optimization.py
```

### 2. Full Constraints (`full_constraints.py`)

Portfolio optimization with all constraint types:
- Cardinality
- Sector constraints
- Transaction costs
- Regulatory constraints

```bash
python examples/full_constraints.py
```

### 3. Backtesting (`backtesting_example.py`)

Out-of-sample backtesting with performance metrics and visualizations.

```bash
python examples/backtesting_example.py
```

**Note**: Requires yfinance and internet connection for market data.

### 4. Robust Optimization (`robust_example.py`)

Robust optimization with uncertainty sets and sensitivity analysis.

```bash
python examples/robust_example.py
```

## Running Examples

All examples should be run from the project root:

```bash
# Activate virtual environment (if using)
source backend/venv/bin/activate  # Windows: backend\venv\Scripts\activate

# Run example
python examples/simple_optimization.py
```

## Requirements

- All backend dependencies installed
- For backtesting: yfinance package
- For visualizations: matplotlib, seaborn

## Customization

Modify the examples to:
- Change problem size
- Adjust constraints
- Use different data sources
- Experiment with solver options

