from pydantic_settings import BaseSettings
from typing import List


class Settings(BaseSettings):
    """Application settings"""
    
    # App
    APP_NAME: str = "Agent Benchmark API"
    DEBUG: bool = False
    VERSION: str = "0.1.0"
    
    # Database
    DATABASE_URL: str = "postgresql+asyncpg://agentbench:password@localhost/agentbench"
    
    # Redis
    REDIS_URL: str = "redis://localhost:6379/0"
    
    # Celery
    CELERY_BROKER_URL: str = "redis://localhost:6379/1"
    CELERY_RESULT_BACKEND: str = "redis://localhost:6379/2"
    
    # CORS
    CORS_ORIGINS: List[str] = ["http://localhost:3000", "http://localhost:4321"]
    
    # API Keys (from env)
    OPENAI_API_KEY: str | None = None
    ANTHROPIC_API_KEY: str | None = None
    
    # Docker
    DOCKER_HOST: str = "unix:///var/run/docker.sock"
    
    # SWE-bench
    SWEBENCH_DATASET_PATH: str = "./data/swebench"
    
    # Security
    SECRET_KEY: str = "change-me-in-production"
    ENCRYPTION_KEY: str = "change-me-in-production"  # For API key encryption
    
    class Config:
        env_file = ".env"
        case_sensitive = True


settings = Settings()
