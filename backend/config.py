"""
Configuration management for the backend application.
"""
from pydantic_settings import BaseSettings
from typing import List
import os


class Settings(BaseSettings):
    """Application settings."""
    
    # Environment
    ENVIRONMENT: str = "development"  # development, production
    
    # API Configuration
    API_HOST: str = "0.0.0.0"
    API_PORT: int = 8000
    API_RELOAD: bool = True
    
    # CORS Configuration
    CORS_ORIGINS: List[str] = [
        "http://localhost:3000",
        "http://localhost:5173"
    ]
    
    # Solver Configuration
    SOLVER_MAX_ITERATIONS: int = 10000
    SOLVER_TIME_LIMIT: int = 3600  # seconds
    SOLVER_OPTIMALITY_TOLERANCE: float = 1e-6
    
    # Data Configuration
    DATA_DIR: str = os.path.join(os.path.dirname(os.path.dirname(__file__)), "data")
    CACHE_DIR: str = os.path.join(os.path.dirname(os.path.dirname(__file__)), "data", "cache")
    
    # Logging
    LOG_LEVEL: str = "INFO"
    LOG_FILE: str = "logs/app.log"
    
    class Config:
        env_file = ".env"
        env_file_encoding = "utf-8"
        case_sensitive = True


# Global settings instance
settings = Settings()



