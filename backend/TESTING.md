# Testing & Deployment Guide

## Running Tests

### Unit Tests
```bash
cd backend
poetry run pytest tests/unit/ -v
```

### Integration Tests
```bash
# Start test services
docker-compose -f docker-compose.test.yml up -d

# Run tests
poetry run pytest tests/integration/ -v

# Cleanup
docker-compose -f docker-compose.test.yml down
```

### All Tests with Coverage
```bash
poetry run pytest --cov=app --cov-report=html --cov-report=term
```

### View Coverage Report
```bash
open htmlcov/index.html
```

## Using Postman Collection

### Import Collection
1. Open Postman
2. Click "Import"
3. Select `postman_collection.json`
4. Collection will be imported with all endpoints

### Variables
The collection uses these variables:
- `base_url`: API base URL (default: http://localhost:8000)
- `model_id`: Auto-populated when creating a model
- `agent_id`: Auto-populated when creating an agent
- `run_id`: Auto-populated when creating a run

### Testing Flow
1. **Health Check** - Verify API is running
2. **Create Model** - Creates a model and saves ID
3. **Test Connection** - Verify model works
4. **List Tools** - See available tools
5. **Create Agent** - Creates agent using model ID
6. **Create Run** - Starts benchmark run
7. **Monitor Progress** - Check run status

## Docker Deployment

### Development
```bash
# Start all services
docker-compose up -d

# View logs
docker-compose logs -f backend

# Stop services
docker-compose down
```

### Production
```bash
# Copy and edit environment
cp .env.production .env
nano .env  # Edit with your values

# Deploy
./scripts/deploy.sh

# Check status
docker-compose ps

# View logs
docker-compose logs -f backend worker
```

### Services
- **Backend API**: http://localhost:8000
- **API Docs**: http://localhost:8000/api/docs
- **Flower (Celery Monitor)**: http://localhost:5555
- **PostgreSQL**: localhost:5432
- **Redis**: localhost:6379

## CI/CD Pipeline

### GitHub Actions
The pipeline runs on:
- Push to `main` or `develop`
- Pull requests to `main` or `develop`

### Stages
1. **Lint** - Black, Ruff, mypy
2. **Test** - pytest with coverage
3. **Build** - Docker image build
4. **Deploy** - Auto-deploy to staging/production

### Required Secrets
Add these to GitHub repository secrets:
- `GITHUB_TOKEN` (auto-provided)
- Add deployment secrets as needed

## Manual Deployment

### 1. Build Images
```bash
docker-compose build
```

### 2. Run Migrations
```bash
docker-compose run --rm backend poetry run alembic upgrade head
```

### 3. Start Services
```bash
docker-compose up -d
```

### 4. Verify
```bash
curl http://localhost:8000/health
```

## Monitoring

### Celery Tasks (Flower)
```bash
open http://localhost:5555
```

### Database
```bash
docker-compose exec postgres psql -U agentbench -d agentbench
```

### Logs
```bash
# All services
docker-compose logs -f

# Specific service
docker-compose logs -f backend
docker-compose logs -f worker
```

## Troubleshooting

### Reset Database
```bash
docker-compose down -v
docker-compose up -d postgres
sleep 5
docker-compose run --rm backend poetry run alembic upgrade head
```

### Clear Redis
```bash
docker-compose exec redis redis-cli FLUSHALL
```

### Rebuild Everything
```bash
docker-compose down -v
docker-compose build --no-cache
docker-compose up -d
```

## Performance Tuning

### Backend Workers
Edit `docker-compose.yml`:
```yaml
backend:
  command: uvicorn app.main:app --host 0.0.0.0 --port 8000 --workers 8
```

### Celery Concurrency
Edit `docker-compose.yml`:
```yaml
worker:
  command: celery -A app.worker.celery_app worker --loglevel=info --concurrency=8
```

### Database Connections
Edit `app/db/session.py`:
```python
engine = create_async_engine(
    settings.DATABASE_URL,
    pool_size=50,
    max_overflow=20
)
```
