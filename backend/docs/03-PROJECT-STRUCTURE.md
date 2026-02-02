# Backend Project Structure

## Objetivo

Detalhar a estrutura completa de diretórios e arquivos do backend, com exemplos de código para cada componente.

## Estrutura Completa

```
backend/
├── app/
│   ├── __init__.py
│   ├── main.py                           # Entry point FastAPI
│   ├── config.py                         # Settings (Pydantic)
│   │
│   ├── api/                              # API Layer (FastAPI routes)
│   │   ├── __init__.py
│   │   ├── models.py                    # /api/models endpoints
│   │   ├── agents.py                    # /api/agents endpoints
│   │   └── runs.py                      # /api/runs endpoints
│   │
│   ├── services/                         # Service Layer (Business logic)
│   │   ├── __init__.py
│   │   ├── model_service.py
│   │   ├── agent_service.py
│   │   ├── run_service.py
│   │   └── encryption.py
│   │
│   ├── core/                             # Core Layer (Domain logic)
│   │   ├── __init__.py
│   │   │
│   │   ├── providers/                   # Model providers
│   │   │   ├── __init__.py
│   │   │   ├── base.py                 # ModelProvider interface
│   │   │   ├── registry.py             # ProviderRegistry
│   │   │   ├── openai_provider.py
│   │   │   └── ollama_provider.py
│   │   │
│   │   ├── agents/                      # Agent system
│   │   │   ├── __init__.py
│   │   │   ├── factory.py              # Agent creation mediator
│   │   │   ├── swe_agent_engine.py      # SWE-agent adapter/engine
│   │   │   ├── tools/                  # Native agent tools
│   │   │   └── policies/               # Execution policies
│   │   │
│   │   └── runner/                      # Benchmark runner
│   │       ├── __init__.py
│   │       ├── docker_manager.py       # Docker lifecycle
│   │       ├── agent_executor.py       # execution logic
│   │       └── swebench/               # SWE-bench integration
│   │
│   ├── db/                               # Data Layer
│   │   ├── session.py                   # DB session factory
│   │   ├── models/                      # SQLAlchemy models
│   │   │   ├── model.py                # Model table (ModelDB)
│   │   │   └── agent.py                # Agent, Run, TaskExecution, ExecutionStep tables
│   │   └── repositories/               # Repository Pattern
│   │       ├── model_repository.py
│   │       ├── agent_repository.py
│   │       └── run_repository.py
│   │
│   ├── schemas/                          # Pydantic schemas
│   │   ├── __init__.py
│   │   ├── model.py                     # ModelCreate, ModelResponse
│   │   ├── agent.py                     # AgentCreate, AgentResponse
│   │   ├── run.py                       # RunCreate, RunResponse
│   │   ├── execution.py                 # ExecutionResponse
│   │   └── common.py                    # Shared schemas
│   │
│   └── worker/                           # Worker Layer (Celery)
│       ├── __init__.py
│       ├── celery_app.py                # Celery config
│       └── tasks.py                     # Celery tasks
│
├── migrations/                           # Alembic migrations
│   ├── env.py
│   ├── script.py.mako
│   └── versions/
│       └── 001_initial_schema.py
│
├── tests/                                # Tests
│   ├── __init__.py
│   ├── conftest.py                      # Pytest fixtures
│   │
│   ├── unit/                            # Unit tests
│   │   ├── test_providers.py
│   │   ├── test_agents.py
│   │   └── test_runner.py
│   │
│   ├── integration/                     # Integration tests
│   │   ├── test_api.py
│   │   └── test_services.py
│   │
│   └── e2e/                             # End-to-end tests
│       └── test_full_run.py
│
├── scripts/                              # Utility scripts
│   ├── seed_db.py                       # Seed database
│   └── run_dev.sh                       # Dev server script
│
├── .env.example                          # Example env vars
├── .gitignore
├── alembic.ini                          # Alembic config
├── docker-compose.yml                   # Docker Compose
├── Dockerfile                           # Backend Dockerfile
├── pyproject.toml                       # Poetry dependencies
└── README.md
```

## Arquivos Principais

### 1. `app/main.py` (Entry Point)

```python
from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
import structlog

from app.config import settings
from app.api import models, agents, runs, leaderboard, websocket
from app.api.errors import register_error_handlers

# Structured logging
structlog.configure(
    processors=[
        structlog.processors.TimeStamper(fmt="iso"),
        structlog.processors.JSONRenderer()
    ]
)

app = FastAPI(
    title="Agent Benchmark API",
    version="0.1.0",
    docs_url="/api/docs"
)

# CORS
app.add_middleware(
    CORSMiddleware,
    allow_origins=settings.CORS_ORIGINS,
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Register routes
app.include_router(models.router, prefix="/api", tags=["models"])
app.include_router(agents.router, prefix="/api", tags=["agents"])
app.include_router(runs.router, prefix="/api", tags=["runs"])
app.include_router(leaderboard.router, prefix="/api", tags=["leaderboard"])
app.include_router(websocket.router, tags=["websocket"])

# Register error handlers
register_error_handlers(app)

@app.get("/health")
async def health():
    return {"status": "ok"}
```

### 2. `app/config.py` (Settings)

```python
from pydantic_settings import BaseSettings
from typing import List

class Settings(BaseSettings):
    # App
    APP_NAME: str = "Agent Benchmark"
    DEBUG: bool = False
    
    # Database
    DATABASE_URL: str = "postgresql+asyncpg://user:pass@localhost/agentbench"
    
    # Redis
    REDIS_URL: str = "redis://localhost:6379/0"
    
    # Celery
    CELERY_BROKER_URL: str = "redis://localhost:6379/1"
    CELERY_RESULT_BACKEND: str = "redis://localhost:6379/2"
    
    # CORS
    CORS_ORIGINS: List[str] = ["http://localhost:3000"]
    
    # API Keys (from env)
    OPENAI_API_KEY: str | None = None
    ANTHROPIC_API_KEY: str | None = None
    
    # Docker
    DOCKER_HOST: str = "unix:///var/run/docker.sock"
    
    # SWE-bench
    SWEBENCH_DATASET_PATH: str = "./data/swebench"
    
    class Config:
        env_file = ".env"
        case_sensitive = True

settings = Settings()
```

### 3. `pyproject.toml` (Dependencies)

```toml
[tool.poetry]
name = "agent-benchmark-backend"
version = "0.1.0"
description = "Backend for Agent Benchmark Platform"
authors = ["Your Name <you@example.com>"]

[tool.poetry.dependencies]
python = "^3.11"
fastapi = "^0.109.0"
uvicorn = {extras = ["standard"], version = "^0.27.0"}
sqlalchemy = {extras = ["asyncio"], version = "^2.0.25"}
asyncpg = "^0.29.0"
pydantic = "^2.5.0"
pydantic-settings = "^2.1.0"
celery = "^5.3.0"
redis = {extras = ["hiredis"], version = "^5.0.0"}
httpx = "^0.26.0"
docker = "^7.0.0"
alembic = "^1.13.0"
structlog = "^24.1.0"
tenacity = "^8.2.0"
cryptography = "^42.0.0"

[tool.poetry.group.dev.dependencies]
pytest = "^7.4.0"
pytest-asyncio = "^0.23.0"
pytest-cov = "^4.1.0"
black = "^24.0.0"
ruff = "^0.1.0"
mypy = "^1.8.0"
httpx-mock = "^0.11.0"

[build-system]
requires = ["poetry-core"]
build-backend = "poetry.core.masonry.api"

[tool.black]
line-length = 100

[tool.ruff]
line-length = 100
select = ["E", "F", "I"]

[tool.mypy]
python_version = "3.11"
strict = true
```

### 4. `docker-compose.yml`

```yaml
version: '3.8'

services:
  postgres:
    image: postgres:15
    environment:
      POSTGRES_USER: agentbench
      POSTGRES_PASSWORD: dev_password
      POSTGRES_DB: agentbench
    ports:
      - "5432:5432"
    volumes:
      - postgres_data:/var/lib/postgresql/data

  redis:
    image: redis:7-alpine
    ports:
      - "6379:6379"

  backend:
    build: .
    command: uvicorn app.main:app --host 0.0.0.0 --port 8000 --reload
    volumes:
      - .:/app
      - /var/run/docker.sock:/var/run/docker.sock
    ports:
      - "8000:8000"
    environment:
      DATABASE_URL: postgresql+asyncpg://agentbench:dev_password@postgres/agentbench
      REDIS_URL: redis://redis:6379/0
      CELERY_BROKER_URL: redis://redis:6379/1
    depends_on:
      - postgres
      - redis

  worker:
    build: .
    command: celery -A app.worker.celery_app worker --loglevel=info
    volumes:
      - .:/app
      - /var/run/docker.sock:/var/run/docker.sock
    environment:
      DATABASE_URL: postgresql+asyncpg://agentbench:dev_password@postgres/agentbench
      REDIS_URL: redis://redis:6379/0
      CELERY_BROKER_URL: redis://redis:6379/1
    depends_on:
      - postgres
      - redis

volumes:
  postgres_data:
```

### 5. `Dockerfile`

```dockerfile
FROM python:3.11-slim

WORKDIR /app

# Install system dependencies
RUN apt-get update && apt-get install -y \
    gcc \
    postgresql-client \
    && rm -rf /var/lib/apt/lists/*

# Install Poetry
RUN pip install poetry

# Copy dependency files
COPY pyproject.toml poetry.lock ./

# Install dependencies
RUN poetry config virtualenvs.create false \
    && poetry install --no-interaction --no-ansi

# Copy application
COPY . .

# Run
CMD ["uvicorn", "app.main:app", "--host", "0.0.0.0", "--port", "8000"]
```

### 6. `.env.example`

```bash
# Database
DATABASE_URL=postgresql+asyncpg://agentbench:password@localhost/agentbench

# Redis
REDIS_URL=redis://localhost:6379/0

# Celery
CELERY_BROKER_URL=redis://localhost:6379/1
CELERY_RESULT_BACKEND=redis://localhost:6379/2

# API Keys
OPENAI_API_KEY=sk-...
ANTHROPIC_API_KEY=sk-ant-...

# CORS
CORS_ORIGINS=["http://localhost:3000"]

# Debug
DEBUG=true
```

## Scripts de Desenvolvimento

### `scripts/run_dev.sh`

```bash
#!/bin/bash

# Start services
docker-compose up -d postgres redis

# Wait for postgres
sleep 3

# Run migrations
poetry run alembic upgrade head

# Seed database (optional)
poetry run python scripts/seed_db.py

# Start backend
poetry run uvicorn app.main:app --reload --host 0.0.0.0 --port 8000
```

### `scripts/seed_db.py`

```python
import asyncio
from app.db.session import AsyncSessionLocal
from app.db.models.model import ModelDB

async def seed():
    async with AsyncSessionLocal() as session:
        # Create example model
        model = ModelDB(
            name="GPT-4o Example",
            provider="openai",
            model_name="gpt-4o",
            capabilities={"function_calling": True}
        )
        session.add(model)
        await session.commit()
        print("Database seeded!")

if __name__ == "__main__":
    asyncio.run(seed())
```

## Comandos Úteis

```bash
# Setup
poetry install
cp .env.example .env

# Database
poetry run alembic upgrade head
poetry run alembic revision --autogenerate -m "description"

# Run
poetry run uvicorn app.main:app --reload

# Worker
poetry run celery -A app.worker.celery_app worker --loglevel=info

# Tests
poetry run pytest
poetry run pytest --cov=app tests/

# Lint
poetry run black .
poetry run ruff check .
poetry run mypy app/
```

## Melhorias Futuras

1. **Multi-stage Docker**: Build otimizado
2. **Health checks**: Liveness/readiness probes
3. **Secrets management**: Vault ou AWS Secrets Manager
4. **CI/CD**: GitHub Actions para testes e deploy
