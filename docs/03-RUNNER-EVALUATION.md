# Runner & Evaluation System

## Objetivo

O **Runner** é o orquestrador que executa benchmarks. Ele pega uma configuração de run, distribui tasks para workers, gerencia Docker containers, e coleta resultados.

## Responsabilidades

1. **Job Queue**: Receber runs e enfileirar para execução
2. **Task Distribution**: Distribuir tasks entre workers
3. **Docker Management**: Criar/destruir containers por task
4. **SWE-bench Integration**: Usar harness oficial para avaliação
5. **Result Collection**: Coletar patches, logs, e resultados de testes
6. **Progress Tracking**: Atualizar status em tempo real

## Estrutura de Pastas

```
backend/app/
├── core/runner/
│   ├── __init__.py
│   ├── agent_executor.py          # Execution logic (SimpleAgent)
│   ├── docker_manager.py          # Docker container lifecycle
│   └── swebench/                  # SWE-bench dataset & harness
├── worker/
│   └── tasks.py                   # Celery tasks (Orchestrator)
└── db/repositories/
    └── run_repository.py          # Data access for runs & executions
```

## Arquitetura de Execução

```
┌──────────────────────────────────────────────────────────┐
│                  API (FastAPI)                           │
│  POST /api/runs → Create run job                         │
└──────────────────────────────────────────────────────────┘
                        │
                        ▼
┌──────────────────────────────────────────────────────────┐
│                  Redis Queue                             │
│  Job: {run_id, agent_config, tasks[]}                    │
└──────────────────────────────────────────────────────────┘
                        │
                        ▼
┌──────────────────────────────────────────────────────────┐
│              Celery Worker (tasks.py)                    │
│  1. Load agent & model config                            │
│  2. Identify tasks (dataset loading)                     │
│  3. For each task:                                       │
│     → Dispatch execute_task.delay()                      │
└──────────────────────────────────────────────────────────┘
                        │
        ┌───────────────┼───────────────┐
        ▼               ▼               ▼
┌─────────────┐ ┌─────────────┐ ┌─────────────┐
│  Worker 1   │ │  Worker 2   │ │  Worker N   │
│  Task A     │ │  Task B     │ │  Task Z     │
└─────────────┘ └─────────────┘ └─────────────┘
        │               │               │
        ▼               ▼               ▼
┌─────────────┐ ┌─────────────┐ ┌─────────────┐
│  Docker A   │ │  Docker B   │ │  Docker Z   │
│  SWE-bench  │ │  SWE-bench  │ │  SWE-bench  │
└─────────────┘ └─────────────┘ └─────────────┘
        │               │               │
        └───────────────┼───────────────┘
                        ▼
                ┌──────────────┐
                │  PostgreSQL  │
                │  Results     │
                └──────────────┘
```

## Run Configuration

```json
{
  "run_id": "uuid-run-123",
  "agent_id": "uuid-agent-456",
  "dataset": "swe-bench",
  "dataset_version": "lite",
  "tasks": [],  // empty = all tasks
  "filters": {
    "repos": ["django/django"],
    "difficulty": "easy"
  },
  "execution": {
    "parallelism": 4,
    "timeout_per_task": 600,
    "max_retries": 1
  },
  "evaluation": {
    "pass_at_k": 1,
    "docker_image": "swe-bench/sweb.eval:x86_64.latest"
  }
}
```

## Fluxo de Execução (Single Task)

### 1. Setup Phase

```python
# 1. Load task from SWE-bench dataset
task = load_task("django__django-11001")
# {
#   "instance_id": "django__django-11001",
#   "repo": "django/django",
#   "base_commit": "abc123",
#   "problem_statement": "Bug in ...",
#   "test_patch": "diff ...",
#   "hints_text": "..."
# }

# 2. Create Docker container
container = docker_manager.create(
    image="swe-bench/sweb.eval:django",
    task_id=task.instance_id
)

# 3. Clone repo at base_commit
container.exec("git clone ... && git checkout abc123")
```

### 2. Agent Execution Phase

```python
# 4. Initialize agent via Factory
agent = AgentFactory.create(
    policy_type=agent_config.get("policy_type", "react"),
    provider=provider,
    system_prompt=agent_config["system_prompt"],
    tools=agent_config["tools"],
    policy_config=agent_config["policy_config"]
)

# 5. Run agent in container
result = await agent.run(
    task=task,
    model=model_config["model_name"],
    container=container
)
# result = {
#   "patch": "diff ...",
#   "steps": [...],
#   "cost": 0.50,
#   "duration": 120
# }
```

### 3. Evaluation Phase

```python
# 6. Apply patch
docker_mgr.apply_patch(container, result["patch"])

# 7. Run tests (from test_patch / test_command)
test_results = docker_mgr.run_tests(
    container,
    task.get("test_command", "pytest")
)

# 8. Determine pass/fail
status = "success" if test_results["failed"] == 0 else "failure"
```

### 4. Cleanup Phase

```python
# 9. Collect artifacts
logs = container.logs()
final_patch = container.exec("git diff")

# 10. Save to database
save_execution_result(
    run_id=run_id,
    task_id=task.instance_id,
    status=status,
    patch=final_patch,
    logs=logs,
    steps=result.steps
)

# 11. Destroy container
docker_manager.destroy(container)
```

## SWE-bench Integration

### Dataset Loading

SWE-bench fornece datasets em JSON:

```python
# backend/app/core/runner/swebench/dataset.py

def load_dataset(version="lite"):
    """
    Carrega SWE-bench dataset.
    
    Versions:
    - lite: 300 tasks (mais fáceis)
    - verified: 500 tasks (verificados manualmente)
    - full: 2294 tasks (dataset completo)
    """
    url = f"https://swebench.com/data/{version}.json"
    tasks = requests.get(url).json()
    return [Task(**t) for t in tasks]
```

### Docker Images

SWE-bench fornece images pré-configuradas por repo:

```python
# backend/app/core/runner/swebench/docker_images.py

SWEBENCH_IMAGES = {
    "django/django": "swe-bench/sweb.eval.x86_64.django",
    "scikit-learn/scikit-learn": "swe-bench/sweb.eval.x86_64.scikit-learn",
    # ... mais repos
}

def get_image_for_task(task_id: str) -> str:
    repo = extract_repo(task_id)
    return SWEBENCH_IMAGES.get(repo, "swe-bench/sweb.eval:x86_64.latest")
```

### Evaluation Harness

```python
# backend/app/core/runner/swebench/harness.py

def evaluate_patch(task, patch, container):
    """
    Avalia patch usando SWE-bench harness.
    
    Steps:
    1. Apply patch
    2. Install dependencies
    3. Run test_patch
    4. Parse results
    """
    # Apply patch
    container.write_file("patch.diff", patch)
    container.exec("git apply patch.diff")
    
    # Run tests
    test_cmd = f"cd {task.repo_path} && pytest {task.test_file}"
    output = container.exec(test_cmd)
    
    # Parse results
    return parse_pytest_output(output)
```

## Paralelização

### Estratégias

**1. Task-level parallelism** (Recomendado)
- Cada worker pega uma task
- N workers = N tasks simultâneas
- Simples e eficiente

**2. Agent-level parallelism**
- Múltiplos agents rodando mesma task (pass@k)
- Útil para medir variância
- Mais complexo

### Implementação (Celery)

```python
# backend/app/worker/tasks.py

@celery.task
def execute_task(run_id, task_id, agent_config):
    """
    Executa uma task do benchmark.
    """
    try:
        # Setup
        task = load_task(task_id)
        container = create_docker(task)
        agent = create_agent(agent_config)
        
        # Execute
        result = agent.run(task, container)
        
        # Evaluate
        status = evaluate_patch(task, result.patch, container)
        
        # Save
        save_result(run_id, task_id, status, result)
        
    finally:
        cleanup_docker(container)
```

```python
# backend/app/core/runner/orchestrator.py

def start_run(run_config):
    """
    Inicia um benchmark run.
    """
    # Load tasks
    tasks = load_tasks(run_config.dataset, run_config.filters)
    
    # Create run record
    run = create_run(run_config, total_tasks=len(tasks))
    
    # Dispatch tasks to workers
    for task in tasks:
        execute_task.delay(
            run_id=run.id,
            task_id=task.id,
            agent_config=run.agent_config
        )
    
    return run.id
```

## Progress Tracking

### Real-time Updates

```python
# Durante execução, worker atualiza DB:

def execute_task(...):
    # Update: started
    update_task_status(run_id, task_id, "running")
    
    # Execute...
    
    # Update: completed
    update_task_status(run_id, task_id, "success", result)
```

### WebSocket para UI

```python
# backend/app/api/websocket.py

@app.websocket("/ws/runs/{run_id}")
async def run_progress(websocket, run_id):
    """
    Stream de progresso em tempo real.
    """
    while True:
        progress = get_run_progress(run_id)
        await websocket.send_json({
            "completed": progress.completed,
            "total": progress.total,
            "pass_rate": progress.pass_rate
        })
        await asyncio.sleep(1)
```

## Error Handling

### Tipos de Falhas

1. **Agent Error**: Agent crashou ou timeout
2. **Docker Error**: Container falhou
3. **Test Error**: Testes não rodaram
4. **Patch Error**: Patch não aplicou

### Retry Logic

```python
@celery.task(bind=True, max_retries=3)
def execute_task(self, ...):
    try:
        # Execute...
    except DockerError as e:
        # Retry com backoff
        raise self.retry(exc=e, countdown=60)
    except AgentError as e:
        # Não retry (erro do agent)
        save_error(run_id, task_id, str(e))
```

## Database Schema

```sql
CREATE TABLE runs (
    id UUID PRIMARY KEY,
    agent_id UUID REFERENCES agents(id),
    dataset VARCHAR(50),
    status VARCHAR(20),  -- 'pending', 'running', 'completed', 'failed'
    total_tasks INT,
    completed_tasks INT DEFAULT 0,
    passed_tasks INT DEFAULT 0,
    total_cost DECIMAL(10,2) DEFAULT 0,
    started_at TIMESTAMP,
    completed_at TIMESTAMP
);

CREATE TABLE task_executions (
    id UUID PRIMARY KEY,
    run_id UUID REFERENCES runs(id),
    task_id VARCHAR(255),
    status VARCHAR(20),  -- 'success', 'failure', 'error', 'timeout'
    patch TEXT,
    logs TEXT,
    steps JSONB,
    cost DECIMAL(10,2),
    duration_seconds INT,
    created_at TIMESTAMP
);
```

## API Endpoints

### `POST /api/runs`
Inicia novo run.

**Request:**
```json
{
  "agent_id": "uuid-123",
  "dataset": "swe-bench-lite",
  "parallelism": 4
}
```

**Response:**
```json
{
  "run_id": "uuid-run-456",
  "status": "pending",
  "total_tasks": 300
}
```

### `GET /api/runs/{id}`
Status do run.

**Response:**
```json
{
  "run_id": "uuid-run-456",
  "status": "running",
  "progress": {
    "completed": 150,
    "total": 300,
    "pass_rate": 0.25
  }
}
```

### `GET /api/runs/{id}/tasks`
Lista tasks do run.

### `POST /api/runs/{id}/cancel`
🚧 **Backlog**: Cancela run em andamento e interrompe workers Celery.

## Pontos de Atenção

### 1. Docker Resource Limits
- Limitar CPU/RAM por container
- Evitar fork bombs e memory leaks
- Timeout agressivo (10 min/task)

### 2. Disk Space
- Cada container pode usar GBs
- Cleanup agressivo após execução
- Monitorar disk usage

### 3. Network Isolation
- Containers NÃO devem ter acesso à internet (segurança)
- Exceto se tool `search_web` estiver habilitada

### 4. Reproducibility
- Usar mesma Docker image version
- Fixar commits do repo
- Salvar seed do agent

## Melhorias Futuras

1. **Spot instances**: Usar VMs baratas para workers
2. **Caching**: Cachear resultados de tasks já executadas
3. **Adaptive timeout**: Timeout baseado em complexidade da task
4. **Live debugging**: Attach to container durante execução
