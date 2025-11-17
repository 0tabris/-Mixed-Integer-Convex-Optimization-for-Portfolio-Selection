"""
Main FastAPI application for Portfolio Optimization API.
"""
from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from config import settings
from middleware.error_handler import setup_error_handlers
from middleware.logging import setup_logging
from middleware.rate_limit import rate_limit_middleware
from middleware.security import security_middleware
from monitoring import monitoring_middleware

# Initialize FastAPI app
app = FastAPI(
    title="Portfolio Optimization API",
    description="Mixed-Integer Convex Optimization for Portfolio Selection",
    version="1.0.0"
)

# Setup security middleware (first)
app.middleware("http")(security_middleware)

# Setup rate limiting middleware
app.middleware("http")(rate_limit_middleware)

# Setup monitoring middleware
app.middleware("http")(monitoring_middleware)

# Setup CORS
app.add_middleware(
    CORSMiddleware,
    allow_origins=settings.CORS_ORIGINS,
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Setup logging and error handling
setup_logging()
setup_error_handlers(app)


@app.get("/")
async def root():
    """Root endpoint."""
    return {
        "message": "Portfolio Optimization API",
        "version": "1.0.0",
        "docs": "/docs"
    }


@app.get("/health")
async def health_check():
    """Health check endpoint."""
    return {"status": "healthy"}


# Import and include routers
from backend.api import portfolio, data, benchmark, backtest, metrics

app.include_router(portfolio.router)
app.include_router(data.router)
app.include_router(benchmark.router)
app.include_router(backtest.router)
app.include_router(metrics.router)


if __name__ == "__main__":
    import uvicorn
    uvicorn.run(
        "main:app",
        host=settings.API_HOST,
        port=settings.API_PORT,
        reload=settings.API_RELOAD
    )

