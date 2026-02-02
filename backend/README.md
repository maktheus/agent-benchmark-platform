# Agent Benchmark - Backend

Backend API for the Agent Benchmark Platform.

## Stack

- **FastAPI**: Async REST API + WebSocket
- **SQLAlchemy 2.0**: Async ORM
- **PostgreSQL 15**: Database
- **Celery + Redis**: Task queue
- **Docker**: Container management
- **Alembic**: Database migrations

## Quick Start

### 1. Install Dependencies

```bash
# Install Poetry
curl -sSL https://install.python-poetry.org | python3 -

# Install dependencies
poetry install
```

### 2. Setup Environment

```bash
cp .env.example .env
# Edit .env with your configuration
```

### 3. Start Services

```bash
# Start PostgreSQL and Redis
docker-compose up -d postgres redis

# Run migrations
poetry run alembic upgrade head

# Start backend
poetry run uvicorn app.main:app --reload
```

### 4. Start Worker (Optional)

```bash
# In another terminal
poetry run celery -A app.worker.celery_app worker --loglevel=info
```

## Development

### Run Tests

```bash
poetry run pytest
poetry run pytest --cov=app
```

### Create Migration

```bash
poetry run alembic revision --autogenerate -m "description"
poetry run alembic upgrade head
```

### Code Quality

```bash
# Format
poetry run black .

# Lint
poetry run ruff check .

# Type check
poetry run mypy app/
```

## API Documentation

Once running, visit:
- Swagger UI: http://localhost:8000/api/docs
- ReDoc: http://localhost:8000/api/redoc

## Project Structure

```
backend/
├── app/
│   ├── api/              # API routes & Errors
│   ├── core/             # Business logic
│   ├── db/               # Database models & Repositories
│   │   ├── repositories/ # Repository Pattern implementation
│   ├── schemas/          # Pydantic schemas
│   ├── services/         # Services layer (Business Logic)
│   ├── worker/           # Celery tasks
│   ├── config.py         # Settings
│   └── main.py           # FastAPI app
├── migrations/           # Alembic migrations
├── tests/                # Tests
├── docker-compose.yml
├── Dockerfile
└── pyproject.toml
```

## Environment Variables

See `.env.example` for all available variables.

## License

MIT
