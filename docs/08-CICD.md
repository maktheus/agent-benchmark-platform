# CI/CD Pipeline

## Visão Geral

Pipeline completo de Continuous Integration e Continuous Deployment para garantir qualidade e velocidade de entrega.

---

## 1. Arquitetura CI/CD

```
┌──────────────┐
│ Git Push     │
└──────┬───────┘
       │
       ▼
┌──────────────────────────────────────┐
│ GitHub Actions                       │
│ • Lint                               │
│ • Type Check                         │
│ • Unit Tests                         │
│ • Integration Tests                  │
│ • E2E Tests                          │
│ • Build                              │
└──────┬───────────────────────────────┘
       │
       ▼
┌──────────────────────────────────────┐
│ Quality Gates                        │
│ • Coverage > 80%                     │
│ • No critical bugs                   │
│ • Performance benchmarks             │
└──────┬───────────────────────────────┘
       │
       ▼
┌──────────────────────────────────────┐
│ Deploy                               │
│ • Staging (auto)                     │
│ • Production (manual approval)       │
└──────────────────────────────────────┘
```

---

## 2. Backend CI/CD

### 2.1 Lint & Format

```yaml
# .github/workflows/backend-ci.yml
name: Backend CI

on:
  push:
    branches: [main, develop]
    paths:
      - 'backend/**'
  pull_request:
    paths:
      - 'backend/**'

jobs:
  lint:
    runs-on: ubuntu-latest
    steps:
      - uses: actions/checkout@v3
      
      - name: Set up Python
        uses: actions/setup-python@v4
        with:
          python-version: '3.11'
      
      - name: Install Poetry
        run: |
          curl -sSL https://install.python-poetry.org | python3 -
          echo "$HOME/.local/bin" >> $GITHUB_PATH
      
      - name: Install dependencies
        run: |
          cd backend
          poetry install
      
      - name: Run Black
        run: |
          cd backend
          poetry run black --check .
      
      - name: Run Ruff
        run: |
          cd backend
          poetry run ruff check .
      
      - name: Run mypy
        run: |
          cd backend
          poetry run mypy app/
```

### 2.2 Tests

```yaml
  test:
    runs-on: ubuntu-latest
    services:
      postgres:
        image: postgres:15
        env:
          POSTGRES_PASSWORD: test
          POSTGRES_DB: test
        options: >-
          --health-cmd pg_isready
          --health-interval 10s
          --health-timeout 5s
          --health-retries 5
      
      redis:
        image: redis:7-alpine
        options: >-
          --health-cmd "redis-cli ping"
          --health-interval 10s
          --health-timeout 5s
          --health-retries 5
    
    steps:
      - uses: actions/checkout@v3
      
      - name: Set up Python
        uses: actions/setup-python@v4
        with:
          python-version: '3.11'
      
      - name: Install dependencies
        run: |
          cd backend
          poetry install
      
      - name: Run tests
        env:
          DATABASE_URL: postgresql://postgres:test@localhost/test
          REDIS_URL: redis://localhost:6379/0
        run: |
          cd backend
          poetry run pytest --cov=app --cov-report=xml --cov-report=term
      
      - name: Upload coverage
        uses: codecov/codecov-action@v3
        with:
          file: ./backend/coverage.xml
          flags: backend
```

### 2.3 Build Docker Image

```yaml
  build:
    runs-on: ubuntu-latest
    needs: [lint, test]
    steps:
      - uses: actions/checkout@v3
      
      - name: Set up Docker Buildx
        uses: docker/setup-buildx-action@v2
      
      - name: Login to GitHub Container Registry
        uses: docker/login-action@v2
        with:
          registry: ghcr.io
          username: ${{ github.actor }}
          password: ${{ secrets.GITHUB_TOKEN }}
      
      - name: Build and push
        uses: docker/build-push-action@v4
        with:
          context: ./backend
          push: true
          tags: |
            ghcr.io/${{ github.repository }}/backend:${{ github.sha }}
            ghcr.io/${{ github.repository }}/backend:latest
          cache-from: type=gha
          cache-to: type=gha,mode=max
```

---

## 3. Frontend CI/CD

### 3.1 Lint & Type Check

```yaml
# .github/workflows/frontend-ci.yml
name: Frontend CI

on:
  push:
    branches: [main, develop]
    paths:
      - 'frontend/**'
  pull_request:
    paths:
      - 'frontend/**'

jobs:
  lint:
    runs-on: ubuntu-latest
    steps:
      - uses: actions/checkout@v3
      
      - name: Setup Node.js
        uses: actions/setup-node@v3
        with:
          node-version: '20'
          cache: 'npm'
          cache-dependency-path: frontend/package-lock.json
      
      - name: Install dependencies
        run: |
          cd frontend
          npm ci
      
      - name: Run ESLint
        run: |
          cd frontend
          npm run lint
      
      - name: Type check
        run: |
          cd frontend
          npm run type-check
```

### 3.2 Tests

```yaml
  test:
    runs-on: ubuntu-latest
    steps:
      - uses: actions/checkout@v3
      
      - name: Setup Node.js
        uses: actions/setup-node@v3
        with:
          node-version: '18'
          cache: 'npm'
          cache-dependency-path: frontend/package-lock.json
      
      - name: Install dependencies
        run: |
          cd frontend
          npm ci
      
      - name: Run unit tests
        run: |
          cd frontend
          npm test
      
      - name: Run Visual tests (Paparazzi)
        run: |
          cd frontend
          npx playwright install --with-deps
          npm run test:visual
      
      - name: Run E2E tests
        run: |
          cd frontend
          npm run test:e2e
      
      - name: Upload test results
        if: failure()
        uses: actions/upload-artifact@v3
        with:
          name: playwright-results
          path: frontend/test-results/
```

### 3.3 Build

```yaml
  build:
    runs-on: ubuntu-latest
    needs: [lint, test]
    steps:
      - uses: actions/checkout@v3
      
      - name: Setup Node.js
        uses: actions/setup-node@v3
        with:
          node-version: '18'
          cache: 'npm'
          cache-dependency-path: frontend/package-lock.json
      
      - name: Install dependencies
        run: |
          cd frontend
          npm ci
      
      - name: Build
        run: |
          cd frontend
          npm run build
      
      - name: Upload build artifacts
        uses: actions/upload-artifact@v3
        with:
          name: frontend-dist
          path: frontend/dist/
```

---

## 4. Deployment

### 4.1 Staging (Auto)

```yaml
# .github/workflows/deploy-staging.yml
name: Deploy to Staging

on:
  push:
    branches: [develop]

jobs:
  deploy:
    runs-on: ubuntu-latest
    environment: staging
    steps:
      - uses: actions/checkout@v3
      
      - name: Deploy to staging
        run: |
          # Deploy via SSH, Docker Compose, or cloud provider
          echo "Deploying to staging..."
      
      - name: Run smoke tests
        run: |
          curl -f https://staging.agentbench.com/health || exit 1
      
      - name: Notify Slack
        uses: slackapi/slack-github-action@v1
        with:
          payload: |
            {
              "text": "✅ Deployed to staging: ${{ github.sha }}"
            }
        env:
          SLACK_WEBHOOK_URL: ${{ secrets.SLACK_WEBHOOK }}
```

### 4.2 Production (Manual Approval)

```yaml
# .github/workflows/deploy-production.yml
name: Deploy to Production

on:
  workflow_dispatch:
    inputs:
      version:
        description: 'Version to deploy'
        required: true

jobs:
  deploy:
    runs-on: ubuntu-latest
    environment:
      name: production
      url: https://agentbench.com
    steps:
      - uses: actions/checkout@v3
        with:
          ref: ${{ github.event.inputs.version }}
      
      - name: Deploy backend
        run: |
          # Deploy backend (e.g., via Kubernetes, Docker Swarm, etc.)
          echo "Deploying backend..."
      
      - name: Deploy frontend
        run: |
          # Deploy frontend (e.g., to CDN, S3, etc.)
          echo "Deploying frontend..."
      
      - name: Run smoke tests
        run: |
          curl -f https://agentbench.com/health || exit 1
      
      - name: Create GitHub Release
        uses: actions/create-release@v1
        env:
          GITHUB_TOKEN: ${{ secrets.GITHUB_TOKEN }}
        with:
          tag_name: ${{ github.event.inputs.version }}
          release_name: Release ${{ github.event.inputs.version }}
          draft: false
          prerelease: false
```

---

## 5. Quality Gates

### 5.1 Code Coverage

```yaml
# .github/workflows/quality-gates.yml
name: Quality Gates

on: [pull_request]

jobs:
  coverage:
    runs-on: ubuntu-latest
    steps:
      - uses: actions/checkout@v3
      
      - name: Check coverage
        run: |
          # Run tests with coverage
          # Fail if coverage < 80%
          if [ $(coverage report | grep TOTAL | awk '{print $4}' | sed 's/%//') -lt 80 ]; then
            echo "Coverage below 80%"
            exit 1
          fi
```

### 5.2 Performance Benchmarks

```yaml
  performance:
    runs-on: ubuntu-latest
    steps:
      - uses: actions/checkout@v3
      
      - name: Run Lighthouse
        uses: treosh/lighthouse-ci-action@v9
        with:
          urls: |
            https://staging.agentbench.com
          budgetPath: ./lighthouse-budget.json
          uploadArtifacts: true
```

**lighthouse-budget.json:**
```json
{
  "performance": 90,
  "accessibility": 95,
  "best-practices": 90,
  "seo": 90
}
```

---

## 6. Monitoring & Alerting

### 6.1 Sentry (Error Tracking)

```python
# backend/app/main.py
import sentry_sdk

sentry_sdk.init(
    dsn=settings.SENTRY_DSN,
    environment=settings.ENVIRONMENT,
    traces_sample_rate=0.1
)
```

### 6.2 Prometheus + Grafana (Metrics)

```yaml
# docker-compose.monitoring.yml
version: '3.8'

services:
  prometheus:
    image: prom/prometheus
    volumes:
      - ./prometheus.yml:/etc/prometheus/prometheus.yml
    ports:
      - "9090:9090"
  
  grafana:
    image: grafana/grafana
    ports:
      - "3000:3000"
    environment:
      - GF_SECURITY_ADMIN_PASSWORD=admin
```

### 6.3 Uptime Monitoring

```yaml
# .github/workflows/uptime-check.yml
name: Uptime Check

on:
  schedule:
    - cron: '*/5 * * * *'  # Every 5 minutes

jobs:
  check:
    runs-on: ubuntu-latest
    steps:
      - name: Check production
        run: |
          curl -f https://agentbench.com/health || exit 1
      
      - name: Notify if down
        if: failure()
        uses: slackapi/slack-github-action@v1
        with:
          payload: |
            {
              "text": "🚨 Production is DOWN!"
            }
        env:
          SLACK_WEBHOOK_URL: ${{ secrets.SLACK_WEBHOOK }}
```

---

## 7. Database Migrations

### 7.1 Auto-migrate em Deploy

```yaml
# deploy script
- name: Run migrations
  run: |
    cd backend
    poetry run alembic upgrade head
```

### 7.2 Rollback Strategy

```bash
# Rollback última migration
alembic downgrade -1

# Rollback para versão específica
alembic downgrade abc123
```

---

## 8. Secrets Management

### 8.1 GitHub Secrets

```
Settings → Secrets and variables → Actions

Secrets:
- OPENAI_API_KEY
- ANTHROPIC_API_KEY
- DATABASE_URL
- SENTRY_DSN
- SLACK_WEBHOOK_URL
```

### 8.2 Uso em Workflows

```yaml
- name: Run tests
  env:
    OPENAI_API_KEY: ${{ secrets.OPENAI_API_KEY }}
  run: npm test
```

---

## 9. Branch Strategy

```
main (production)
  ↑
  │ PR + approval
  │
develop (staging)
  ↑
  │ PR + CI pass
  │
feature/xyz
```

**Regras:**
- `main`: Protected, requires approval
- `develop`: Protected, auto-deploy to staging
- `feature/*`: Create from develop, merge back via PR

---

## 10. Release Process

### 10.1 Semantic Versioning

```
v1.2.3
│ │ │
│ │ └─ Patch (bug fixes)
│ └─── Minor (new features, backward compatible)
└───── Major (breaking changes)
```

### 10.2 Changelog

```markdown
# Changelog

## [1.2.0] - 2026-01-21

### Added
- Multi-dataset support (HumanEval, MBPP)
- Custom benchmark creation

### Fixed
- WebSocket reconnection bug
- Cost calculation precision

### Changed
- Improved trace viewer performance
```

---

## Próximos Passos

1. [ ] Setup GitHub Actions
2. [ ] Configure Sentry
3. [ ] Setup Prometheus + Grafana
4. [ ] Create staging environment
5. [ ] Document runbook
