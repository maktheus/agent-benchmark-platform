# Testing Strategy

## Visão Geral

```
┌─────────────────────────────────────────────────────────┐
│                    Testing Pyramid                      │
│                                                         │
│                      ┌─────┐                            │
│                      │ E2E │  (Playwright)              │
│                      └─────┘                            │
│                   ┌───────────┐                         │
│                   │Integration│  (Pytest + Vitest)      │
│                   └───────────┘                         │
│              ┌───────────────────┐                      │
│              │       Unit        │  (Pytest + Vitest)   │
│              └───────────────────┘                      │
└─────────────────────────────────────────────────────────┘
```

## 1. Backend Testing (Python)

### Stack
- **pytest**: Framework principal
- **pytest-asyncio**: Para testes async
- **httpx-mock**: Mock de HTTP requests
- **pytest-cov**: Coverage

### Estrutura

```
backend/tests/
├── conftest.py                 # Fixtures globais
├── unit/                       # Unit tests
│   ├── test_providers/
│   │   ├── test_openai.py
│   │   ├── test_ollama.py
│   │   └── test_registry.py
│   ├── test_agents/
│   │   ├── test_agent.py
│   │   ├── test_factory.py
│   │   └── test_tools.py
│   └── test_runner/
│       ├── test_agent_executor.py
│       └── test_docker_manager.py
│
├── integration/                # Integration tests
│   ├── test_api/
│   │   ├── test_models.py
│   │   ├── test_agents.py
│   │   └── test_runs.py
│   ├── test_services/
│   │   ├── test_model_service.py
│   │   └── test_run_service.py
│   └── test_db/
│       └── test_repositories.py
│
└── e2e/                        # End-to-end tests
    └── test_full_run.py
```

### Unit Tests

**Objetivo:** Testar lógica isolada (sem DB, sem HTTP)

```python
# tests/unit/test_providers/test_openai.py
import pytest
from httpx import Response
from respx import MockRouter

from app.core.providers.openai_provider import OpenAIProvider

@pytest.mark.asyncio
async def test_openai_chat(respx_mock: MockRouter):
    """Test OpenAI chat completion"""
    # Arrange
    provider = OpenAIProvider(api_key="test-key")
    
    respx_mock.post("https://api.openai.com/v1/chat/completions").mock(
        return_value=Response(200, json={
            "choices": [{
                "message": {"content": "Hello!"}
            }],
            "usage": {"total_tokens": 10}
        })
    )
    
    # Act
    result = await provider.chat(
        messages=[{"role": "user", "content": "Hi"}],
        model="gpt-4o",
        params={"temperature": 0.7}
    )
    
    # Assert
    assert result.content == "Hello!"
    assert result.usage.total_tokens == 10

@pytest.mark.asyncio
async def test_openai_retry_on_rate_limit(respx_mock: MockRouter):
    """Test retry logic on rate limit"""
    provider = OpenAIProvider(api_key="test-key")
    
    # First call: 429 (rate limit)
    # Second call: 200 (success)
    respx_mock.post("https://api.openai.com/v1/chat/completions").mock(
        side_effect=[
            Response(429, json={"error": "rate_limit"}),
            Response(200, json={"choices": [{"message": {"content": "OK"}}]})
        ]
    )
    
    result = await provider.chat(
        messages=[{"role": "user", "content": "Hi"}],
        model="gpt-4o",
        params={}
    )
    
    assert result.content == "OK"
```

### Integration Tests

**Objetivo:** Testar integração entre componentes (com DB, sem HTTP externo)

```python
# tests/integration/test_api/test_models.py
import pytest
from httpx import AsyncClient
from sqlalchemy.ext.asyncio import AsyncSession

from app.main import app
from app.db.models.model import ModelDB

@pytest.mark.asyncio
async def test_create_model(client: AsyncClient, db: AsyncSession):
    """Test POST /api/models"""
    # Arrange
    payload = {
        "name": "Test Model",
        "provider": "openai",
        "model_name": "gpt-4o",
        "api_key": "sk-test"
    }
    
    # Act
    response = await client.post("/api/models", json=payload)
    
    # Assert
    assert response.status_code == 201
    data = response.json()
    assert data["name"] == "Test Model"
    assert data["provider"] == "openai"
    
    # Verify DB
    model = await db.get(ModelDB, data["id"])
    assert model is not None
    assert model.name == "Test Model"

@pytest.mark.asyncio
async def test_list_models(client: AsyncClient, db: AsyncSession):
    """Test GET /api/models"""
    # Arrange: Create test models
    model1 = ModelDB(name="Model 1", provider="openai", model_name="gpt-4o")
    model2 = ModelDB(name="Model 2", provider="ollama", model_name="llama3")
    db.add_all([model1, model2])
    await db.commit()
    
    # Act
    response = await client.get("/api/models")
    
    # Assert
    assert response.status_code == 200
    data = response.json()
    assert len(data["models"]) == 2
```

### E2E Tests

**Objetivo:** Testar fluxo completo (com DB, com mocks de APIs externas)

```python
# tests/e2e/test_full_run.py
import pytest
from httpx import AsyncClient
from respx import MockRouter

@pytest.mark.asyncio
async def test_full_benchmark_run(
    client: AsyncClient,
    db: AsyncSession,
    respx_mock: MockRouter
):
    """Test complete benchmark run flow"""
    
    # 1. Create model
    model_response = await client.post("/api/models", json={
        "name": "Test GPT",
        "provider": "openai",
        "model_name": "gpt-4o",
        "api_key": "sk-test"
    })
    model_id = model_response.json()["id"]
    
    # 2. Create agent
    agent_response = await client.post("/api/agents", json={
        "name": "Test Agent",
        "model_id": model_id,
        "system_prompt": "You are a test agent",
        "tools": ["search", "edit"]
    })
    agent_id = agent_response.json()["id"]
    
    # 3. Mock OpenAI API
    respx_mock.post("https://api.openai.com/v1/chat/completions").mock(
        return_value=Response(200, json={
            "choices": [{"message": {"content": "Fixed!"}}]
        })
    )
    
    # 4. Create run
    run_response = await client.post("/api/runs", json={
        "agent_id": agent_id,
        "dataset": "swe-bench-lite",
        "tasks": ["test-task-1"]  # Single task for speed
    })
    run_id = run_response.json()["run_id"]
    
    # 5. Wait for completion (poll)
    import asyncio
    for _ in range(30):  # Max 30s
        status_response = await client.get(f"/api/runs/{run_id}")
        status = status_response.json()["status"]
        if status in ["completed", "failed"]:
            break
        await asyncio.sleep(1)
    
    # 6. Verify results
    assert status == "completed"
    final_response = await client.get(f"/api/runs/{run_id}")
    data = final_response.json()
    assert data["progress"]["total"] == 1
    assert data["progress"]["completed"] == 1
```

### Fixtures

```python
# tests/conftest.py
import pytest
from httpx import AsyncClient
from sqlalchemy.ext.asyncio import create_async_engine, AsyncSession
from sqlalchemy.orm import sessionmaker

from app.main import app
from app.db.base import Base
from app.config import settings

@pytest.fixture
async def db():
    """Database fixture (in-memory SQLite)"""
    engine = create_async_engine(
        "sqlite+aiosqlite:///:memory:",
        echo=False
    )
    
    async with engine.begin() as conn:
        await conn.run_sync(Base.metadata.create_all)
    
    async_session = sessionmaker(
        engine, class_=AsyncSession, expire_on_commit=False
    )
    
    async with async_session() as session:
        yield session
    
    await engine.dispose()

@pytest.fixture
async def client(db):
    """HTTP client fixture"""
    async with AsyncClient(app=app, base_url="http://test") as ac:
        yield ac
```

## 2. Frontend Testing (TypeScript)

### Stack
- **Vitest**: Framework principal (compatível com Vite)
- **@testing-library/react**: Para testar islands
- **Playwright**: Para E2E

### Estrutura

```
frontend/tests/
├── unit/                       # Unit tests
│   ├── lib/
│   │   ├── api.test.ts
│   │   └── cache.test.ts
│   └── islands/
│       ├── ModelForm.test.tsx
│       └── RunProgress.test.tsx
│
├── integration/                # Integration tests
│   └── pages/
│       ├── models.test.ts
│       └── leaderboard.test.ts
│
└── e2e/                        # E2E tests (Playwright)
    ├── models.spec.ts
    ├── agents.spec.ts
    └── runs.spec.ts
```

### Unit Tests (Islands)

```typescript
// tests/unit/islands/ModelForm.test.tsx
import { describe, it, expect, vi } from 'vitest';
import { render, screen, fireEvent, waitFor } from '@testing-library/react';
import ModelForm from '@/islands/ModelForm';
import { api } from '@/lib/api';

// Mock API
vi.mock('@/lib/api', () => ({
  api: {
    post: vi.fn()
  }
}));

describe('ModelForm', () => {
  it('should render form fields', () => {
    render(<ModelForm />);
    
    expect(screen.getByLabelText('Name')).toBeInTheDocument();
    expect(screen.getByLabelText('Provider')).toBeInTheDocument();
    expect(screen.getByLabelText('API Key')).toBeInTheDocument();
  });
  
  it('should submit form data', async () => {
    const mockPost = vi.mocked(api.post);
    mockPost.mockResolvedValue({ id: '123', name: 'Test Model' });
    
    render(<ModelForm />);
    
    // Fill form
    fireEvent.change(screen.getByLabelText('Name'), {
      target: { value: 'Test Model' }
    });
    fireEvent.change(screen.getByLabelText('Provider'), {
      target: { value: 'openai' }
    });
    
    // Submit
    fireEvent.click(screen.getByText('Create Model'));
    
    // Verify API call
    await waitFor(() => {
      expect(mockPost).toHaveBeenCalledWith('/api/models', {
        name: 'Test Model',
        provider: 'openai'
      });
    });
  });
});
```

### E2E Tests (Playwright)

```typescript
// tests/e2e/models.spec.ts
import { test, expect } from '@playwright/test';

test.describe('Models Page', () => {
  test('should create new model', async ({ page }) => {
    // Navigate to models page
    await page.goto('/models');
    
    // Click "New Model" button
    await page.click('text=New Model');
    
    // Fill form
    await page.fill('input[name="name"]', 'Test GPT');
    await page.selectOption('select[name="provider"]', 'openai');
    await page.fill('input[name="api_key"]', 'sk-test');
    
    // Submit
    await page.click('button[type="submit"]');
    
    // Verify redirect to model details
    await expect(page).toHaveURL(/\/models\/[a-z0-9-]+/);
    await expect(page.locator('h1')).toContainText('Test GPT');
  });
  
  test('should list models', async ({ page }) => {
    await page.goto('/models');
    
    // Verify table exists
    await expect(page.locator('table')).toBeVisible();
    
    // Verify columns
        await expect(page.locator('th')).toContainText(['Name', 'Provider', 'Status']);
  });
});

### 7. Visual Regression Testing ("Paparazzi")

**Objetivo:** Garantir que as mudanças de código não quebrem a interface visual ou o sistema de temas.

- **Tool:** Playwright Visual Comparisons
- **Storage:** Git LFS (for baseline snapshots)
- **Targets:**
  - Dashboard (Light/Dark themes)
  - Model Registry cards
  - Trace Viewer steps

```typescript
// Example visual test
test('dashboard visual consistency', async ({ page }) => {
  await page.goto('/');
  await expect(page).toHaveScreenshot('dashboard-main.png');
});
```

## 3. Coverage Goals

```
┌─────────────────┬──────────┬──────────┐
│ Component       │ Target   │ Critical │
├─────────────────┼──────────┼──────────┤
│ Core Logic      │ 90%      │ 100%     │
│ API Routes      │ 80%      │ 90%      │
│ Services        │ 85%      │ 95%      │
│ Repositories    │ 80%      │ 90%      │
│ Islands         │ 70%      │ 80%      │
│ Overall         │ 80%      │ 90%      │
└─────────────────┴──────────┴──────────┘
```

## 4. CI/CD Integration

```yaml
# .github/workflows/test.yml
name: Tests

on: [push, pull_request]

jobs:
  backend-tests:
    runs-on: ubuntu-latest
    steps:
      - uses: actions/checkout@v3
      - uses: actions/setup-python@v4
        with:
          python-version: '3.11'
      
      - name: Install dependencies
        run: |
          cd backend
          pip install poetry
          poetry install
      
      - name: Run tests
        run: |
          cd backend
          poetry run pytest --cov=app --cov-report=xml
      
      - name: Upload coverage
        uses: codecov/codecov-action@v3
  
  frontend-tests:
    runs-on: ubuntu-latest
    steps:
      - uses: actions/checkout@v3
      - uses: actions/setup-node@v3
        with:
          node-version: '18'
      
      - name: Install dependencies
        run: |
          cd frontend
          npm ci
      
      - name: Run unit tests
        run: |
          cd frontend
          npm test
      
      - name: Run E2E tests
        run: |
          cd frontend
          npx playwright install
          npm run test:e2e
```

## Comandos

```bash
# Backend
cd backend
poetry run pytest                    # All tests
poetry run pytest tests/unit         # Unit only
poetry run pytest --cov=app          # With coverage
poetry run pytest -v -s              # Verbose

# Frontend
cd frontend
npm test                             # Unit tests
npm run test:visual                  # Visual Regression (Paparazzi)
npm run test:visual:update           # Update baseline snapshots
npm run test:e2e                     # E2E tests
```
