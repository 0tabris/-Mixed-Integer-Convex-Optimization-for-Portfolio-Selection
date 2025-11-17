# Backend - Portfolio Optimization API

Backend service for Mixed-Integer Convex Optimization Portfolio Selection.

## Setup

### 1. Create Virtual Environment

```bash
python -m venv venv
source venv/bin/activate  # On Windows: venv\Scripts\activate
```

### 2. Install Dependencies

```bash
pip install -r requirements.txt
```

### 3. Configure Environment

```bash
cp .env.example .env
# Edit .env with your configuration
```

### 4. Run the Application

```bash
uvicorn main:app --reload --host 0.0.0.0 --port 8000
```

Or use the FastAPI CLI:

```bash
fastapi dev main.py
```

## Project Structure

```
backend/
├── api/              # REST API endpoints
├── services/         # Business logic services
├── models/          # Data models (Pydantic)
├── middleware/       # Middleware components
├── main.py          # FastAPI application
├── config.py        # Configuration
└── requirements.txt # Dependencies
```

## API Documentation

Once the server is running, visit:
- API Docs: http://localhost:8000/docs
- Alternative Docs: http://localhost:8000/redoc

## Development

### Running Tests

```bash
pytest tests/
```

### Code Formatting

```bash
black backend/
isort backend/
```

## Dependencies

- **FastAPI**: Modern web framework
- **cvxpy**: Convex optimization
- **numpy/scipy**: Numerical computing
- **pandas**: Data manipulation
- **pydantic**: Data validation



