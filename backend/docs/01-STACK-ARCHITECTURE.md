# Backend Stack & Architecture

## Objetivo

Definir a stack tecnológica do backend, justificar escolhas, e explicar como os componentes se comunicam.

## Stack Escolhida

### Core Framework: FastAPI

**Por que FastAPI?**

✅ **Performance**: Baseado em Starlette/Uvicorn (async nativo)
✅ **Type Safety**: Validação automática via Pydantic
✅ **Auto-docs**: Swagger/OpenAPI gerado automaticamente
✅ **WebSocket**: Suporte nativo para real-time
✅ **Async**: Perfeito para I/O-bound tasks (API calls, DB queries)

**Alternativas consideradas:**
- Django REST: Mais pesado, síncrono por padrão
- Flask: Menos features out-of-the-box
- **Decisão: FastAPI** (melhor custo-benefício)

### Database: PostgreSQL

**Por que PostgreSQL?**

✅ **JSONB**: Suporte nativo para dados semi-estruturados (configs, traces)
✅ **Performance**: Excelente para queries complexas (leaderboard)
✅ **ACID**: Transações confiáveis
✅ **Materialized Views**: Para leaderboard otimizado
✅ **Partitioning**: Escala bem com muitos dados

**Alternativas consideradas:**
- SQLite: Simples, mas não escala
- MongoDB: Menos adequado para relações complexas
- **Decisão: PostgreSQL** (melhor para analytics)

### ORM: SQLAlchemy 2.0

**Por que SQLAlchemy?**

✅ **Maduro**: Biblioteca battle-tested
✅ **Async**: Suporte a async/await (SQLAlchemy 2.0+)
✅ **Migrations**: Alembic integrado
✅ **Type hints**: Compatível com mypy

### Task Queue: Celery + Redis

**Por que Celery?**

✅ **Maduro**: Padrão da indústria para Python
✅ **Distribuído**: Múltiplos workers em paralelo
✅ **Retry logic**: Built-in retry com backoff
✅ **Monitoring**: Flower para dashboard

**Por que Redis?**

✅ **Performance**: In-memory, extremamente rápido
✅ **Pub/Sub**: Para WebSocket real-time
✅ **Cache**: Pode cachear leaderboard
✅ **Simple**: Fácil de configurar

**Alternativas consideradas:**
- RabbitMQ: Mais complexo, overkill
- **Decisão: Redis** (simplicidade + performance)

### Validação: Pydantic

**Por que Pydantic?**

✅ **Integrado**: FastAPI usa nativamente
✅ **Type safety**: Validação em runtime
✅ **Serialização**: JSON automático
✅ **Config management**: Para settings

### HTTP Client: httpx

**Por que httpx?**

✅ **Async**: Suporta async/await
✅ **HTTP/2**: Mais eficiente
✅ **Timeout**: Controle fino de timeouts
✅ **Retry**: Retry automático

**Uso:**
- Chamar APIs de modelos (OpenAI, Anthropic, Ollama)

### Docker SDK: docker-py

**Por que docker-py?**

✅ **Oficial**: Mantido pela Docker Inc.
✅ **Completo**: Todas as operações Docker
✅ **Pythonic**: API intuitiva

**Uso:**
- Criar/destruir containers para SWE-bench

## Arquitetura em Camadas

```
┌─────────────────────────────────────────────────────────┐
│                    API Layer (FastAPI)                  │
│  • Routes (/api/models, /api/agents, etc.)              │
│  • Request validation (Pydantic)                        │
│  • Response serialization                               │
│  • WebSocket handlers                                   │
└─────────────────────────────────────────────────────────┘
                        │
                        ▼
┌─────────────────────────────────────────────────────────┐
│                  Service Layer                          │
│  • ModelService (CRUD de modelos)                       │
│  • AgentService (CRUD de agents)                        │
│  • RunService (Orquestração de runs)                    │
│  • Business logic                                       │
└─────────────────────────────────────────────────────────┘
                        │
        ┌───────────────┼───────────────┐
        ▼               ▼               ▼
┌──────────────┐ ┌──────────────┐ ┌──────────────┐
│ Core Layer   │ │ Data Layer   │ │ Worker Layer │
│              │ │              │ │              │
│ • Providers  │ │ • Models       │ │ • Celery       │
│ • Agents     │ │ • Repositories │ │   tasks        │
│ • Runner/    │ │ • Migrations   │ │ • Docker mgmt  │
│   Execution  │ └──────────────┘ └──────────────┘
└──────────────┘
```

### 1. API Layer (app/api/)

**Responsabilidade:** Expor endpoints REST e WebSocket

```python
# app/api/models.py
from fastapi import APIRouter, Depends
from app.services.model_service import ModelService

router = APIRouter(prefix="/api/models")

@router.post("/")
async def create_model(
    model: ModelCreate,
    service: ModelService = Depends()
):
    return await service.create(model)
```

**Padrão:**
- Routers separados por recurso
- Dependency Injection para services
- Validação via Pydantic schemas

### 2. Service Layer (app/services/)

**Responsabilidade:** Business logic e orquestração

```python
# app/services/model_service.py
class ModelService:
    def __init__(self, db: AsyncSession):
        self.db = db
        self.repo = ModelRepository(db)
    
    async def create(self, model: ModelCreate):
        # 1. Validar conexão com provider
        provider = ProviderRegistry.get(model.provider)
        if not await provider.validate_connection():
            raise InvalidProviderError()
        
        # 2. Detectar capabilities
        capabilities = await provider.capabilities(model.model_name)
        
        # 3. Salvar no DB
        return await self.repo.create(model, capabilities)
```

**Padrão:**
- Um service por domínio (Model, Agent, Run)
- Services chamam Repositories para DB
- Services chamam Core layer para lógica complexa

### 3. Core Layer (app/core/)

**Responsabilidade:** Lógica de negócio pura (sem DB, sem HTTP)

```python
# app/core/providers/openai_provider.py
class OpenAIProvider(ModelProvider):
    async def chat(self, messages, model, params):
        response = await self.client.chat.completions.create(
            model=model,
            messages=messages,
            temperature=params.temperature,
            # ...
        )
        return self._parse_response(response)
```

**Padrão:**
- Interfaces abstratas (ModelProvider, Tool, Policy)
- Implementações concretas (OpenAIProvider, OllamaProvider)
- Zero dependências de FastAPI/DB

### 4. Data Layer (app/db/)

**Responsabilidade:** Acesso a dados

```python
# app/db/repositories/model_repository.py
class ModelRepository:
    def __init__(self, db: AsyncSession):
        self.db = db
    
    async def create(self, model: ModelCreate):
        db_model = ModelDB(**model.dict())
        self.db.add(db_model)
        await self.db.commit()
        return db_model
```

**Padrão:**
- Repository pattern
- Async SQLAlchemy
- Separação de Models (SQLAlchemy) e Schemas (Pydantic)

### 5. Worker Layer (app/worker/)

**Responsabilidade:** Background jobs (Celery)

```python
# app/worker/tasks.py
@celery.task
def execute_task(run_id, task_id, agent_config):
    # Executa task do benchmark
    # Roda em processo separado
    pass
```

## Estrutura de Diretórios Completa

```
backend/
├── app/
│   ├── __init__.py
│   ├── main.py                    # FastAPI app
│   ├── config.py                  # Settings (Pydantic)
│   │
│   ├── api/                       # API Layer
│   │   ├── __init__.py
│   │   ├── deps.py               # Dependencies (DB session, etc.)
│   │   ├── models.py             # /api/models routes
│   │   ├── agents.py             # /api/agents routes
│   │   ├── runs.py               # /api/runs routes
│   │   ├── leaderboard.py        # /api/leaderboard routes
│   │   └── websocket.py          # WebSocket handlers
│   │
│   ├── services/                  # Service Layer
│   │   ├── __init__.py
│   │   ├── model_service.py
│   │   ├── agent_service.py
│   │   └── run_service.py
│   │
│   ├── core/                      # Core Layer
│   │   ├── providers/            # Model providers
│   │   │   ├── __init__.py
│   │   │   ├── base.py
│   │   │   ├── openai_provider.py
│   │   │   ├── ollama_provider.py
│   │   │   └── registry.py
│   │   │
│   │   ├── agents/               # Agent system
│   │   │   ├── __init__.py
│   │   │   ├── agent.py
│   │   │   ├── factory.py
│   │   │   ├── tools/
│   │   │   ├── policies/
│   │   │   └── prompts/
│   │   │
│   │   └── runner/               # Benchmark runner
│   │       ├── __init__.py
│   │       ├── orchestrator.py
│   │       ├── docker_manager.py
│   │       └── swebench/
│   │
│   ├── db/                        # Data Layer
│   │   ├── __init__.py
│   │   ├── base.py               # Base model
│   │   ├── session.py            # DB session
│   │   ├── models/               # SQLAlchemy models
│   │   │   ├── model.py
│   │   │   ├── agent.py
│   │   │   └── run.py
│   │   └── repositories/         # Repositories
│   │       ├── model_repository.py
│   │       ├── agent_repository.py
│   │       └── run_repository.py
│   │
│   ├── schemas/                   # Pydantic schemas
│   │   ├── __init__.py
│   │   ├── model.py
│   │   ├── agent.py
│   │   └── run.py
│   │
│   └── worker/                    # Worker Layer
│       ├── __init__.py
│       ├── celery_app.py
│       └── tasks.py
│
├── migrations/                    # Alembic migrations
│   └── versions/
│
├── tests/
│   ├── unit/
│   ├── integration/
│   └── e2e/
│
├── pyproject.toml                 # Poetry dependencies
├── Dockerfile
└── docker-compose.yml
```

## Dependency Management: Poetry

**Por que Poetry?**

✅ **Determinístico**: Lock file garante reprodutibilidade
✅ **Simples**: Um comando para tudo
✅ **Moderno**: Padrão PEP 517/518

```toml
# pyproject.toml
[tool.poetry]
name = "agent-benchmark-backend"
version = "0.1.0"

[tool.poetry.dependencies]
python = "^3.11"
fastapi = "^0.109.0"
uvicorn = {extras = ["standard"], version = "^0.27.0"}
sqlalchemy = {extras = ["asyncio"], version = "^2.0.25"}
asyncpg = "^0.29.0"
pydantic = "^2.5.0"
pydantic-settings = "^2.1.0"
celery = "^5.3.0"
redis = "^5.0.0"
httpx = "^0.26.0"
docker = "^7.0.0"
alembic = "^1.13.0"

[tool.poetry.group.dev.dependencies]
pytest = "^7.4.0"
pytest-asyncio = "^0.23.0"
black = "^24.0.0"
ruff = "^0.1.0"
mypy = "^1.8.0"
```

## Configuration Management

```python
# app/config.py
from pydantic_settings import BaseSettings

class Settings(BaseSettings):
    # Database
    DATABASE_URL: str = "postgresql+asyncpg://user:pass@localhost/agentbench"
    
    # Redis
    REDIS_URL: str = "redis://localhost:6379/0"
    
    # Celery
    CELERY_BROKER_URL: str = "redis://localhost:6379/1"
    
    # API Keys (via env vars)
    OPENAI_API_KEY: str | None = None
    ANTHROPIC_API_KEY: str | None = None
    
    # Docker
    DOCKER_HOST: str = "unix:///var/run/docker.sock"
    
    class Config:
        env_file = ".env"

settings = Settings()
```

## Logging & Monitoring

```python
# app/main.py
import logging
import structlog

# Structured logging
structlog.configure(
    processors=[
        structlog.processors.TimeStamper(fmt="iso"),
        structlog.processors.JSONRenderer()
    ]
)

logger = structlog.get_logger()

@app.middleware("http")
async def log_requests(request, call_next):
    logger.info("request", method=request.method, path=request.url.path)
    response = await call_next(request)
    logger.info("response", status=response.status_code)
    return response
```

## Testing Strategy

### Unit Tests
```python
# tests/unit/test_openai_provider.py
@pytest.mark.asyncio
async def test_openai_chat():
    provider = OpenAIProvider(api_key="test")
    # Mock httpx
    with respx.mock:
        respx.post("https://api.openai.com/v1/chat/completions").mock(
            return_value=httpx.Response(200, json={...})
        )
        result = await provider.chat(messages=[...])
        assert result.content == "expected"
```

### Integration Tests
```python
# tests/integration/test_model_service.py
@pytest.mark.asyncio
async def test_create_model(db_session):
    service = ModelService(db_session)
    model = await service.create(ModelCreate(...))
    assert model.id is not None
```

## Pontos de Atenção

### 1. Async/Await Everywhere
- FastAPI é async
- SQLAlchemy deve usar AsyncSession
- httpx deve usar AsyncClient
- **Nunca** bloquear event loop

### 2. Error Handling
```python
# app/api/errors.py
from fastapi import HTTPException

class ModelNotFoundError(HTTPException):
    def __init__(self, model_id: str):
        super().__init__(
            status_code=404,
            detail=f"Model {model_id} not found"
        )
```

### 3. Security
- API keys em env vars (nunca no código)
- Encrypt API keys no DB (Fernet)
- Rate limiting (slowapi)
- CORS configurado corretamente

## Melhorias Futuras

1. **Observability**: OpenTelemetry para tracing distribuído
2. **Caching**: Redis cache para leaderboard
3. **Rate limiting**: Por usuário/API key
4. **Multi-tenancy**: Suporte a múltiplos usuários
