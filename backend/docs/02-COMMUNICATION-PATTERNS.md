# Backend Communication Patterns

## Objetivo

Explicar como os diferentes componentes do backend se comunicam entre si e com sistemas externos.

## Visão Geral de Comunicação

```
┌──────────────┐         ┌──────────────┐         ┌──────────────┐
│   Frontend   │◄───────►│  FastAPI     │◄───────►│  PostgreSQL  │
│   (Astro)    │  HTTP   │   Backend    │  SQL    │              │
└──────────────┘         └──────────────┘         └──────────────┘
                                │
                    ┌───────────┼───────────┐
                    │           │           │
                    ▼           ▼           ▼
            ┌──────────┐ ┌──────────┐ ┌──────────┐
            │  Redis   │ │  Celery  │ │  Docker  │
            │  Cache   │ │  Workers │ │  Engine  │
            └──────────┘ └──────────┘ └──────────┘
                                │
                                ▼
                        ┌──────────────┐
                        │ Model APIs   │
                        │ (OpenAI,     │
                        │  Ollama...)  │
                        └──────────────┘
```

## 1. Frontend ↔ Backend (HTTP/REST + WebSocket)

### REST API (Síncrono)

**Padrão Request/Response:**

```typescript
// Frontend (Astro)
const response = await fetch('/api/models', {
  method: 'POST',
  headers: {'Content-Type': 'application/json'},
  body: JSON.stringify({
    name: 'GPT-4o',
    provider: 'openai',
    api_key: 'sk-...'
  })
});
const model = await response.json();
```

```python
# Backend (FastAPI)
@router.post("/api/models")
async def create_model(model: ModelCreate):
    return await model_service.create(model)
```

**Características:**
- Síncrono: Frontend espera resposta
- Stateless: Cada request é independente
- JSON: Formato de dados padrão

### WebSocket (Real-time)

**Padrão Pub/Sub para Progress Updates:**

```typescript
// Frontend
const ws = new WebSocket('ws://localhost:8000/ws/runs/uuid-123');
ws.onmessage = (event) => {
  const progress = JSON.parse(event.data);
  updateUI(progress);
};
```

```python
# Backend
@app.websocket("/ws/runs/{run_id}")
async def run_progress(websocket: WebSocket, run_id: str):
    await websocket.accept()
    
    # Subscribe to Redis pub/sub
    pubsub = redis.pubsub()
    await pubsub.subscribe(f"run:{run_id}:progress")
    
    async for message in pubsub.listen():
        await websocket.send_json(message['data'])
```

**Quando usar:**
- ✅ Progress updates de runs
- ✅ Live logs de execução
- ❌ CRUD operations (usar REST)

## 2. API Layer ↔ Service Layer (Dependency Injection)

**Padrão: Dependency Injection via FastAPI**

```python
# app/api/deps.py
async def get_db() -> AsyncGenerator[AsyncSession, None]:
    async with AsyncSessionLocal() as session:
        yield session

def get_model_service(db: AsyncSession = Depends(get_db)) -> ModelService:
    return ModelService(db)
```

```python
# app/api/models.py
@router.post("/api/models")
async def create_model(
    model: ModelCreate,
    service: ModelService = Depends(get_model_service)
):
    return await service.create(model)
```

**Vantagens:**
- ✅ Testável: Fácil mockar dependencies
- ✅ Limpo: Separação de concerns
- ✅ Reutilizável: Services podem ser usados em múltiplos endpoints

## 3. Service Layer ↔ Data Layer (Repository Pattern)

**Padrão: Repository Pattern**

```python
# app/services/model_service.py
class ModelService:
    def __init__(self, db: AsyncSession):
        self.repo = ModelRepository(db)
    
    async def create(self, model: ModelCreate):
        # Business logic
        provider = ProviderRegistry.get(model.provider)
        capabilities = await provider.capabilities(model.model_name)
        
        # Data access via repository
        return await self.repo.create(model, capabilities)
```

```python
# app/db/repositories/model_repository.py
class ModelRepository:
    def __init__(self, db: AsyncSession):
        self.db = db
    
    async def create(self, model: ModelCreate, capabilities: dict):
        db_model = ModelDB(**model.dict(), capabilities=capabilities)
        self.db.add(db_model)
        await self.db.commit()
        await self.db.refresh(db_model)
        return db_model
```

**Vantagens:**
- ✅ Abstração: Service não conhece SQL
- ✅ Testável: Fácil mockar repository
- ✅ Reutilizável: Repository pode ser usado em múltiplos services

## 4. Backend ↔ PostgreSQL (Async SQLAlchemy)

**Padrão: Async Connection Pool**

```python
# app/db/session.py
from sqlalchemy.ext.asyncio import create_async_engine, AsyncSession

engine = create_async_engine(
    settings.DATABASE_URL,
    pool_size=20,
    max_overflow=10,
    pool_pre_ping=True  # Verifica conexão antes de usar
)

AsyncSessionLocal = sessionmaker(
    engine,
    class_=AsyncSession,
    expire_on_commit=False
)
```

**Query Patterns:**

```python
# SELECT
async with AsyncSessionLocal() as session:
    result = await session.execute(
        select(ModelDB).where(ModelDB.id == model_id)
    )
    model = result.scalar_one_or_none()

# INSERT
async with AsyncSessionLocal() as session:
    session.add(model)
    await session.commit()

# UPDATE
async with AsyncSessionLocal() as session:
    model = await session.get(ModelDB, model_id)
    model.name = "New Name"
    await session.commit()
```

**Pontos de Atenção:**
- Sempre usar `async with` para garantir cleanup
- Usar `pool_pre_ping` para detectar conexões mortas
- Configurar pool size baseado em carga esperada

## 5. Backend ↔ Redis (Cache + Pub/Sub)

### Cache Pattern

```python
# app/services/leaderboard_service.py
import json
from redis import asyncio as aioredis

class LeaderboardService:
    def __init__(self, redis: aioredis.Redis):
        self.redis = redis
    
    async def get_leaderboard(self, dataset: str):
        # Try cache first
        cache_key = f"leaderboard:{dataset}"
        cached = await self.redis.get(cache_key)
        
        if cached:
            return json.loads(cached)
        
        # Cache miss: query DB
        leaderboard = await self._query_db(dataset)
        
        # Cache for 5 minutes
        await self.redis.setex(
            cache_key,
            300,
            json.dumps(leaderboard)
        )
        
        return leaderboard
```

### Pub/Sub Pattern (Progress Updates)

```python
# Worker publica progresso
async def execute_task(run_id, task_id):
    # ... executa task ...
    
    # Publica progresso
    await redis.publish(
        f"run:{run_id}:progress",
        json.dumps({
            "completed": 150,
            "total": 300,
            "pass_rate": 0.25
        })
    )
```

```python
# WebSocket handler subscreve
@app.websocket("/ws/runs/{run_id}")
async def run_progress(websocket: WebSocket, run_id: str):
    pubsub = redis.pubsub()
    await pubsub.subscribe(f"run:{run_id}:progress")
    
    async for message in pubsub.listen():
        await websocket.send_json(message['data'])
```

## 6. Backend ↔ Celery Workers (Task Queue)

**Padrão: Fire-and-Forget + Status Polling**

### Enfileirar Task

```python
# app/services/run_service.py
from app.worker.tasks import execute_task

class RunService:
    async def start_run(self, run_config: RunConfig):
        # Create run record
        run = await self.repo.create(run_config)
        
        # Dispatch tasks to workers
        for task in run_config.tasks:
            execute_task.delay(
                run_id=str(run.id),
                task_id=task.id,
                agent_config=run.agent_config
            )
        
        return run
```

### Worker Executa

```python
# app/worker/tasks.py
from celery import Celery

celery = Celery('tasks', broker=settings.CELERY_BROKER_URL)

@celery.task(bind=True, max_retries=3)
def execute_task(self, run_id, task_id, agent_config):
    try:
        # Execute task
        result = run_agent(task_id, agent_config)
        
        # Save result to DB
        save_result(run_id, task_id, result)
        
        # Publish progress
        redis.publish(f"run:{run_id}:progress", ...)
        
    except Exception as e:
        # Retry com backoff
        raise self.retry(exc=e, countdown=60)
```

**Vantagens:**
- ✅ Async: Backend não bloqueia
- ✅ Escalável: Múltiplos workers
- ✅ Resiliente: Retry automático

## 7. Workers ↔ Docker (Docker SDK)

**Padrão: Container Lifecycle Management**

```python
# app/core/runner/docker_manager.py
import docker

class DockerManager:
    def __init__(self):
        self.client = docker.from_env()
    
    def create_container(self, task_id: str, image: str):
        container = self.client.containers.run(
            image=image,
            name=f"swebench-{task_id}",
            detach=True,
            mem_limit="4g",
            cpu_quota=200000,  # 2 CPUs
            network_mode="none",  # Isolado
            auto_remove=True
        )
        return container
    
    def exec_command(self, container, cmd: str):
        exit_code, output = container.exec_run(cmd)
        return output.decode()
    
    def destroy_container(self, container):
        container.stop()
        container.remove()
```

**Pontos de Atenção:**
- Sempre limitar recursos (CPU, RAM)
- Isolar network (segurança)
- Cleanup agressivo (disk space)

## 8. Backend ↔ Model APIs (HTTP Client)

**Padrão: Async HTTP Client com Retry**

```python
# app/core/providers/openai_provider.py
import httpx
from tenacity import retry, stop_after_attempt, wait_exponential

class OpenAIProvider:
    def __init__(self, api_key: str):
        self.client = httpx.AsyncClient(
            base_url="https://api.openai.com/v1",
            headers={"Authorization": f"Bearer {api_key}"},
            timeout=60.0
        )
    
    @retry(
        stop=stop_after_attempt(3),
        wait=wait_exponential(multiplier=1, min=4, max=10)
    )
    async def chat(self, messages, model, params):
        response = await self.client.post(
            "/chat/completions",
            json={
                "model": model,
                "messages": messages,
                **params
            }
        )
        response.raise_for_status()
        return response.json()
```

**Pontos de Atenção:**
- Timeout configurado (evitar hang)
- Retry com backoff exponencial
- Rate limiting (respeitar limites da API)

## 9. Error Handling & Propagation

**Padrão: Exception Hierarchy**

```python
# app/core/exceptions.py
class AgentBenchError(Exception):
    """Base exception"""
    pass

class ProviderError(AgentBenchError):
    """Provider-related errors"""
    pass

class ModelNotFoundError(ProviderError):
    """Model not found"""
    pass
```

```python
# app/api/errors.py
from fastapi import HTTPException

@app.exception_handler(ModelNotFoundError)
async def model_not_found_handler(request, exc):
    return JSONResponse(
        status_code=404,
        content={"error": {"code": "MODEL_NOT_FOUND", "message": str(exc)}}
    )
```

## 10. Observability (Logging & Tracing)

**Padrão: Structured Logging**

```python
# app/main.py
import structlog

logger = structlog.get_logger()

@app.middleware("http")
async def log_requests(request, call_next):
    logger.info(
        "request_started",
        method=request.method,
        path=request.url.path,
        client=request.client.host
    )
    
    response = await call_next(request)
    
    logger.info(
        "request_completed",
        status=response.status_code,
        duration=...
    )
    
    return response
```

## Diagrama de Sequência (Create Run)

```
Frontend          API           Service         Worker          Docker
   │               │               │               │               │
   │──POST /runs──>│               │               │               │
   │               │──create()────>│               │               │
   │               │               │──save to DB──>│               │
   │               │               │               │               │
   │               │               │──enqueue─────>│               │
   │<──201 Created─│               │               │               │
   │               │               │               │──spawn────────>│
   │               │               │               │               │
   │               │               │               │<──container───│
   │               │               │               │               │
   │               │               │               │──run agent────>│
   │               │               │               │               │
   │──WS connect──>│               │               │               │
   │               │<──subscribe───│               │               │
   │               │               │<──publish─────│               │
   │<──progress────│               │               │               │
```

## Melhorias Futuras

1. **gRPC**: Para comunicação interna (workers ↔ API)
2. **GraphQL**: Para queries complexas do frontend
3. **Message Queue**: RabbitMQ para garantias de entrega
4. **Service Mesh**: Istio para observability avançada
