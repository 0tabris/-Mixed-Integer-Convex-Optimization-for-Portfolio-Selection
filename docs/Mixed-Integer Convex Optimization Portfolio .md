# Technology Stack Documentation

## Overview

This document provides a comprehensive overview of the technology stack used in the Mixed-Integer Convex Optimization for Portfolio Selection platform, including rationale for technology choices, component descriptions, and real-world use case examples.

---

## Architecture Overview

The platform follows a **modern full-stack architecture** with clear separation between:
- **Backend**: Python-based optimization engine with REST API
- **Frontend**: React/Next.js web application
- **Infrastructure**: Docker containerization for deployment
- **Data**: Market data integration and processing

---

## Backend Stack

### Core Language & Runtime

#### **Python 3.11+**
- **Why**: Industry standard for scientific computing, optimization, and data analysis
- **Benefits**:
  - Extensive ecosystem for numerical computing (NumPy, SciPy, Pandas)
  - Rich optimization libraries (CVXPY, CVXOPT)
  - Excellent integration with commercial solvers (Gurobi, CPLEX)
  - Strong community support for financial and mathematical applications
- **Use Case**: All optimization algorithms, data processing, and API logic

### Numerical Computing

#### **NumPy (≥1.24.0)**
- **Why**: Foundation for all numerical operations
- **Benefits**:
  - Efficient array operations for large-scale matrix computations
  - Optimized C implementations for performance
  - Standard interface for scientific Python
- **Use Case**: Covariance matrices, portfolio weights, matrix-vector products

#### **SciPy (≥1.10.0)**
- **Why**: Advanced scientific computing capabilities
- **Benefits**:
  - Sparse matrix support for large problems
  - Optimization algorithms (active-set methods)
  - Statistical functions for risk metrics
  - Linear algebra operations
- **Use Case**: Sparse matrix operations, QP subproblem solving, statistical computations

#### **Pandas (≥2.0.0)**
- **Why**: Essential for financial data manipulation
- **Benefits**:
  - Time series data handling
  - Efficient data structures for market data
  - Data cleaning and preprocessing
  - Integration with financial data sources
- **Use Case**: Historical returns processing, backtesting data management, market data analysis

### Optimization Frameworks

#### **CVXPY (≥1.3.0)**
- **Why**: High-level modeling language for convex optimization
- **Benefits**:
  - Intuitive mathematical syntax
  - Automatic problem transformation
  - Support for multiple solvers
  - Disciplined Convex Programming (DCP) verification
- **Use Case**: Problem formulation, continuous relaxations, QP subproblems

#### **CVXOPT (≥1.3.0)**
- **Why**: Open-source solver for convex optimization
- **Benefits**:
  - No licensing restrictions
  - Good performance for medium-sized problems
  - Interior-point methods
- **Use Case**: Fallback solver when commercial solvers unavailable

#### **Commercial Solvers (Optional)**
- **Gurobi**: Industry-leading MIQP solver
- **CPLEX**: IBM's optimization solver
- **Why**: For benchmarking and production-grade performance
- **Use Case**: Comparison with custom solver, production deployments

### Web Framework

#### **FastAPI (≥0.104.0)**
- **Why**: Modern, high-performance Python web framework
- **Benefits**:
  - Automatic OpenAPI/Swagger documentation
  - Type validation with Pydantic
  - Async/await support for concurrent requests
  - High performance (comparable to Node.js)
  - Easy integration with Python scientific stack
- **Use Case**: REST API endpoints, request validation, automatic API docs

#### **Uvicorn (≥0.24.0)**
- **Why**: ASGI server for FastAPI
- **Benefits**:
  - High-performance async server
  - HTTP/1.1 and WebSocket support
  - Production-ready with Gunicorn workers
- **Use Case**: Development server, production ASGI server

#### **Gunicorn (≥21.2.0)**
- **Why**: Production WSGI/ASGI server
- **Benefits**:
  - Multiple worker processes
  - Process management and monitoring
  - Production-grade reliability
- **Use Case**: Production deployment with multiple workers

### Data Validation & Settings

#### **Pydantic (≥2.5.0)**
- **Why**: Data validation using Python type annotations
- **Benefits**:
  - Type safety at runtime
  - Automatic JSON schema generation
  - Fast validation
  - Integration with FastAPI
- **Use Case**: Request/response models, configuration validation

#### **Pydantic Settings (≥2.1.0)**
- **Why**: Configuration management
- **Benefits**:
  - Environment variable parsing
  - Type-safe configuration
  - Validation of settings
- **Use Case**: Application configuration, environment-based settings

### Data Sources

#### **yfinance (≥0.2.28)**
- **Why**: Free, reliable market data source
- **Benefits**:
  - No API key required
  - Historical price data
  - Multiple asset classes
  - Easy integration
- **Use Case**: Backtesting, historical data fetching, benchmark data

#### **pandas-datareader (≥0.10.0)**
- **Why**: Additional data source options
- **Benefits**:
  - Multiple data providers
  - Economic data access
  - Fallback options
- **Use Case**: Alternative data sources, economic indicators

### Utilities

#### **python-dotenv (≥1.0.0)**
- **Why**: Environment variable management
- **Benefits**:
  - `.env` file support
  - Development/production configuration
  - Security (keeps secrets out of code)
- **Use Case**: Configuration management, secret handling

#### **psutil (≥5.9.0)**
- **Why**: System and process monitoring
- **Benefits**:
  - Memory usage tracking
  - CPU monitoring
  - Process management
- **Use Case**: Performance monitoring, memory management, resource limits

### Visualization

#### **Matplotlib (≥3.7.0)**
- **Why**: Standard Python plotting library
- **Benefits**:
  - Publication-quality plots
  - Extensive customization
  - Integration with NumPy/Pandas
- **Use Case**: Backtesting visualizations, performance charts, benchmark comparisons

#### **Seaborn (≥0.12.0)**
- **Why**: Statistical visualization
- **Benefits**:
  - Beautiful default styles
  - Statistical plot types
  - Easy to use
- **Use Case**: Performance distributions, correlation heatmaps, statistical analysis

### Testing

#### **pytest (≥7.4.0)**
- **Why**: Industry-standard Python testing framework
- **Benefits**:
  - Simple syntax
  - Fixtures for test data
  - Plugin ecosystem
  - Parallel test execution
- **Use Case**: Unit tests, integration tests, test fixtures

#### **pytest-cov (≥4.1.0)**
- **Why**: Code coverage reporting
- **Benefits**:
  - Coverage metrics
  - HTML reports
  - Integration with pytest
- **Use Case**: Test coverage tracking, quality assurance

#### **httpx (≥0.25.0)**
- **Why**: Modern HTTP client for testing
- **Benefits**:
  - Async support
  - FastAPI TestClient compatibility
  - Modern API
- **Use Case**: API endpoint testing, integration tests

---

## Frontend Stack

### Core Framework

#### **Next.js (≥14.0.0)**
- **Why**: Production-ready React framework
- **Benefits**:
  - Server-side rendering (SSR)
  - Static site generation (SSG)
  - API routes
  - Optimized production builds
  - Built-in routing
  - Image optimization
- **Use Case**: Main frontend framework, page routing, API integration

#### **React (≥18.2.0)**
- **Why**: Industry-standard UI library
- **Benefits**:
  - Component-based architecture
  - Large ecosystem
  - Strong community
  - Performance optimizations
  - Hooks for state management
- **Use Case**: UI components, state management, user interactions

#### **TypeScript (≥5.3.0)**
- **Why**: Type safety for JavaScript
- **Benefits**:
  - Catch errors at compile time
  - Better IDE support
  - Self-documenting code
  - Refactoring safety
- **Use Case**: Type-safe frontend code, API client types, component props

### HTTP Client

#### **Axios (≥1.6.0)**
- **Why**: Promise-based HTTP client
- **Benefits**:
  - Clean API
  - Request/response interceptors
  - Automatic JSON parsing
  - Error handling
- **Use Case**: API calls to backend, request handling

### Form Management

#### **React Hook Form (≥7.48.0)**
- **Why**: Performant form library
- **Benefits**:
  - Minimal re-renders
  - Easy validation
  - Small bundle size
  - TypeScript support
- **Use Case**: Optimization form, constraint configuration, user inputs

#### **Zod (≥3.22.0)**
- **Why**: Schema validation library
- **Benefits**:
  - TypeScript-first
  - Runtime validation
  - Integration with React Hook Form
  - Type inference
- **Use Case**: Form validation, API response validation

### Data Visualization

#### **Recharts (≥2.10.0)**
- **Why**: Composable charting library for React
- **Benefits**:
  - Built on D3.js
  - Responsive charts
  - Easy customization
  - React-friendly
- **Use Case**: Portfolio weight charts, performance visualizations, gap trajectory plots

### Styling

#### **Tailwind CSS (≥3.3.0)**
- **Why**: Utility-first CSS framework
- **Benefits**:
  - Rapid development
  - Consistent design
  - Small production bundle
  - Customizable
- **Use Case**: Component styling, responsive design, UI consistency

#### **PostCSS (≥8.4.0)**
- **Why**: CSS processing
- **Benefits**:
  - Plugin ecosystem
  - Modern CSS features
  - Optimization
- **Use Case**: CSS transformation, autoprefixing

### Testing

#### **Jest (≥29.7.0)**
- **Why**: JavaScript testing framework
- **Benefits**:
  - Zero configuration
  - Snapshot testing
  - Code coverage
  - Fast execution
- **Use Case**: Unit tests, component tests

#### **React Testing Library (≥14.1.0)**
- **Why**: React component testing utilities
- **Benefits**:
  - User-centric testing
  - Accessible queries
  - Best practices
- **Use Case**: Component testing, integration tests

---

## Infrastructure & DevOps

### Containerization

#### **Docker**
- **Why**: Consistent deployment across environments
- **Benefits**:
  - Reproducible builds
  - Isolation
  - Easy scaling
  - Development/production parity
- **Use Case**: Backend and frontend containers, development environment

#### **Docker Compose**
- **Why**: Multi-container orchestration
- **Benefits**:
  - Single command deployment
  - Service networking
  - Volume management
  - Health checks
- **Use Case**: Local development, production deployment, service orchestration

### CI/CD

#### **GitHub Actions**
- **Why**: Integrated CI/CD with GitHub
- **Benefits**:
  - Free for public repos
  - Easy configuration
  - Matrix builds
  - Artifact storage
- **Use Case**: Automated testing, Docker builds, security scanning

---

## Stack Architecture Diagram

```
┌─────────────────────────────────────────────────────────────┐
│                     User Interface Layer                      │
│  ┌──────────────────────────────────────────────────────┐   │
│  │  Next.js + React + TypeScript + Tailwind CSS         │   │
│  │  - Portfolio optimization forms                       │   │
│  │  - Results visualization                             │   │
│  │  - Real-time solver status                           │   │
│  └──────────────────────────────────────────────────────┘   │
└─────────────────────────────────────────────────────────────┘
                            ↕ HTTP/REST
┌─────────────────────────────────────────────────────────────┐
│                      API Layer                                │
│  ┌──────────────────────────────────────────────────────┐   │
│  │  FastAPI + Uvicorn + Pydantic                        │   │
│  │  - Request validation                                 │   │
│  │  - Rate limiting                                      │   │
│  │  - Security headers                                   │   │
│  │  - Monitoring                                         │   │
│  └──────────────────────────────────────────────────────┘   │
└─────────────────────────────────────────────────────────────┘
                            ↕
┌─────────────────────────────────────────────────────────────┐
│                   Business Logic Layer                        │
│  ┌──────────────────────────────────────────────────────┐   │
│  │  Solver Service │ Heuristic Service │ Robust Service  │   │
│  └──────────────────────────────────────────────────────┘   │
└─────────────────────────────────────────────────────────────┘
                            ↕
┌─────────────────────────────────────────────────────────────┐
│                    Core Optimization Layer                    │
│  ┌──────────────────────────────────────────────────────┐   │
│  │  Branch-and-Bound │ Relaxations │ Heuristics          │   │
│  │  CVXPY │ NumPy │ SciPy                                │   │
│  └──────────────────────────────────────────────────────┘   │
└─────────────────────────────────────────────────────────────┘
                            ↕
┌─────────────────────────────────────────────────────────────┐
│                      Data Layer                               │
│  ┌──────────────────────────────────────────────────────┐   │
│  │  yfinance │ Pandas │ NumPy                            │   │
│  │  - Market data                                       │   │
│  │  - Historical returns                                │   │
│  │  - Covariance estimation                             │   │
│  └──────────────────────────────────────────────────────┘   │
└─────────────────────────────────────────────────────────────┘
```

---

## Technology Choice Rationale

### Why Python for Backend?

1. **Scientific Computing Ecosystem**: NumPy, SciPy, and Pandas are industry standards
2. **Optimization Libraries**: CVXPY provides intuitive modeling, integrates with commercial solvers
3. **Data Science Tools**: Rich ecosystem for financial data analysis
4. **Rapid Development**: High-level language speeds up algorithm implementation
5. **Community**: Strong support for mathematical and financial applications

### Why FastAPI over Flask/Django?

1. **Performance**: Comparable to Node.js, faster than Flask/Django
2. **Type Safety**: Native Pydantic integration for validation
3. **Async Support**: Built-in async/await for concurrent requests
4. **Auto Documentation**: Automatic OpenAPI/Swagger generation
5. **Modern Python**: Uses latest Python features (type hints, async)

### Why Next.js over Plain React?

1. **Production Ready**: Built-in optimizations, SSR, SSG
2. **Developer Experience**: File-based routing, API routes
3. **Performance**: Automatic code splitting, image optimization
4. **SEO**: Server-side rendering capabilities
5. **Deployment**: Easy deployment to Vercel, Docker, or any Node.js host

### Why TypeScript?

1. **Type Safety**: Catch errors before runtime
2. **Better IDE Support**: Autocomplete, refactoring
3. **Documentation**: Types serve as inline documentation
4. **Maintainability**: Easier to maintain large codebases
5. **Team Collaboration**: Clearer contracts between components

### Why Docker?

1. **Consistency**: Same environment across dev/staging/production
2. **Isolation**: Dependencies don't conflict
3. **Scalability**: Easy horizontal scaling
4. **Deployment**: Simple deployment to any cloud provider
5. **Reproducibility**: Exact same environment every time

---

## Use Case Examples

### 1. Institutional Asset Management

**Scenario**: A pension fund needs to construct a portfolio with:
- Maximum 50 holdings (cardinality constraint)
- Sector diversification (max 30% per sector)
- Regulatory compliance (max 10% per asset)
- Transaction cost optimization

**Stack Components Used**:
- **Backend**: FastAPI endpoint for optimization
- **Solver**: Custom B&B with cardinality constraints
- **Constraints**: Sector and regulatory constraint handlers
- **Frontend**: Next.js form for constraint configuration
- **Visualization**: Recharts for portfolio composition

**Workflow**:
1. User configures constraints via web interface
2. Frontend sends request to FastAPI backend
3. Solver service formulates MIQP problem
4. B&B solver finds optimal solution
5. Results displayed with interactive charts

### 2. Quantitative Trading Strategy

**Scenario**: A hedge fund wants to:
- Optimize portfolio using factor models (1000+ assets)
- Handle parameter uncertainty with robust optimization
- Backtest strategy on historical data
- Compare performance against benchmark

**Stack Components Used**:
- **Data**: yfinance for historical market data
- **Optimization**: Factor model support in CVXPY
- **Robust**: Ellipsoidal uncertainty sets
- **Backtesting**: Rolling window backtesting engine
- **Metrics**: Performance metrics computation
- **Visualization**: Matplotlib for backtest reports

**Workflow**:
1. Fetch historical data using yfinance
2. Estimate factor model parameters
3. Solve robust optimization problem
4. Run backtest with rolling windows
5. Generate performance report with visualizations

### 3. Research & Development

**Scenario**: Academic researchers need to:
- Benchmark custom solver against commercial solvers
- Generate test problems of varying sizes
- Analyze solver performance and scalability
- Visualize performance metrics

**Stack Components Used**:
- **Problem Generation**: Synthetic problem generator
- **Commercial Solvers**: Gurobi/CPLEX interfaces
- **Benchmarking**: Performance comparison framework
- **Visualization**: Seaborn for statistical plots
- **API**: Benchmark endpoints for programmatic access

**Workflow**:
1. Generate problem suite (10 to 2000 assets)
2. Run benchmarks on multiple solvers
3. Collect performance metrics (time, memory, gap)
4. Generate comparison visualizations
5. Export results for analysis

### 4. Real-Time Portfolio Rebalancing

**Scenario**: An investment advisor needs:
- Real-time optimization as market conditions change
- Async job processing for long-running optimizations
- Status updates during optimization
- Heuristic solutions as fallback

**Stack Components Used**:
- **FastAPI**: Async endpoints for long-running jobs
- **Heuristics**: Fast approximation algorithms
- **Frontend**: Real-time status updates via polling
- **Monitoring**: Performance metrics collection

**Workflow**:
1. User submits optimization request
2. Backend creates async job
3. Solver runs in background
4. Frontend polls for status updates
5. Results returned when complete
6. Heuristic solution available if solver times out

### 5. Regulatory Compliance System

**Scenario**: A bank needs to:
- Ensure portfolios meet regulatory requirements
- Track ESG scores
- Monitor concentration limits
- Generate compliance reports

**Stack Components Used**:
- **Constraints**: Regulatory constraint handler
- **Validation**: Constraint violation detection
- **API**: Compliance checking endpoints
- **Frontend**: Compliance dashboard

**Workflow**:
1. Portfolio submitted for compliance check
2. Regulatory constraints validated
3. Violations reported with details
4. Suggestions for compliance provided
5. Compliance report generated

---

## Performance Characteristics

### Backend Performance
- **API Response Time**: <100ms for simple requests
- **Optimization Time**: 
  - Small problems (10-50 assets): <5 seconds
  - Medium problems (100-500 assets): 30-300 seconds
  - Large problems (1000+ assets): Uses heuristics, <60 seconds
- **Concurrent Requests**: Handles 100+ concurrent requests with Gunicorn workers

### Frontend Performance
- **Initial Load**: <2 seconds (with Next.js optimizations)
- **Page Transitions**: Instant (client-side routing)
- **Chart Rendering**: <500ms for typical datasets
- **Form Validation**: Real-time, <50ms feedback

### Scalability
- **Horizontal Scaling**: Docker containers can be scaled independently
- **Load Balancing**: Multiple backend instances behind load balancer
- **Caching**: Cholesky factorization caching reduces computation
- **Sparse Matrices**: Memory-efficient for large problems

---

## Security Considerations

### Backend Security
- **Rate Limiting**: 60 requests/minute per IP
- **Security Headers**: XSS protection, frame options, CSP
- **Input Validation**: Pydantic models validate all inputs
- **CORS**: Configurable origins
- **Request Size Limits**: 10MB maximum

### Frontend Security
- **TypeScript**: Type safety prevents many vulnerabilities
- **Input Validation**: Zod schemas validate user inputs
- **HTTPS**: Production deployments use HTTPS
- **Environment Variables**: Sensitive data in environment variables

---

## Deployment Options

### Development
```bash
# Backend
cd backend && python main.py

# Frontend
cd frontend && npm run dev
```

### Docker Compose
```bash
docker-compose up -d
```

### Production
- **Backend**: Gunicorn with multiple workers
- **Frontend**: Next.js standalone build
- **Load Balancer**: Nginx or cloud load balancer
- **Database**: Optional (PostgreSQL for persistent storage)
- **Monitoring**: Optional (Datadog, New Relic, Prometheus)

---

## Future Stack Considerations

### Potential Additions
1. **Database**: PostgreSQL for persistent storage of portfolios and results
2. **Message Queue**: Redis/RabbitMQ for async job processing
3. **Caching**: Redis for caching optimization results
4. **Monitoring**: Prometheus + Grafana for metrics
5. **Logging**: ELK stack (Elasticsearch, Logstash, Kibana)
6. **Authentication**: OAuth2/JWT for user authentication
7. **Real-time**: WebSockets for live solver updates

### Scalability Enhancements
1. **Microservices**: Split into separate services (solver, data, API)
2. **Kubernetes**: Container orchestration for production
3. **CDN**: CloudFront/Cloudflare for static assets
4. **Database Sharding**: For very large datasets
5. **Distributed Computing**: Spark/Dask for parallel optimization

---

## Conclusion

This technology stack provides a robust, scalable, and maintainable foundation for a portfolio optimization platform. The combination of Python's scientific computing ecosystem with modern web technologies (FastAPI, Next.js) creates a powerful platform that can handle both research and production use cases.

The stack is designed to:
- **Scale**: From small research problems to large institutional portfolios
- **Perform**: Optimized for both development speed and runtime performance
- **Maintain**: Type safety, testing, and documentation throughout
- **Deploy**: Docker-based deployment for consistency and ease

Each technology choice balances performance, developer experience, and production requirements, resulting in a platform that is both powerful and practical.

