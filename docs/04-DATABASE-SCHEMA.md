# Database Schema

## Objetivo

Definir o schema completo do banco de dados PostgreSQL que armazena modelos, agents, runs, resultados e traces.

## Tecnologia

- **PostgreSQL 15+**: Database principal
- **SQLAlchemy 2.0**: ORM
- **Alembic**: Migrations

## Schema Completo

### 1. Models Table

Armazena modelos cadastrados (SaaS e locais).

```sql
CREATE TABLE models (
    id UUID PRIMARY KEY DEFAULT gen_random_uuid(),
    name VARCHAR(255) NOT NULL,
    provider VARCHAR(50) NOT NULL,  -- 'openai', 'anthropic', 'ollama', 'vllm'
    model_name VARCHAR(255) NOT NULL,
    base_url VARCHAR(512),
    api_key_encrypted TEXT,
    capabilities JSONB NOT NULL,
    default_params JSONB,
    is_active BOOLEAN DEFAULT true,
    created_at TIMESTAMP WITH TIME ZONE DEFAULT NOW(),
    updated_at TIMESTAMP WITH TIME ZONE DEFAULT NOW(),
    UNIQUE(name),
    UNIQUE(provider, model_name, base_url)
);

CREATE INDEX idx_models_provider ON models(provider);
CREATE INDEX idx_models_active ON models(is_active);
```

**Exemplo de row:**
```json
{
  "id": "uuid-123",
  "name": "GPT-4o Production",
  "provider": "openai",
  "model_name": "gpt-4o",
  "capabilities": {
    "function_calling": true,
    "vision": true,
    "context_window": 128000
  },
  "default_params": {
    "temperature": 0.7,
    "max_tokens": 4096
  }
}
```

### 2. Agents Table

Armazena configurações de agents.

```sql
CREATE TABLE agents (
    id UUID PRIMARY KEY,
    name VARCHAR(255) NOT NULL,
    description TEXT,
    model_id UUID REFERENCES models(id) ON DELETE RESTRICT,
    system_prompt TEXT NOT NULL,
    tools JSONB NOT NULL DEFAULT '[]',
    policy_type VARCHAR(50) NOT NULL DEFAULT 'react',
    policy_config JSONB NOT NULL DEFAULT '{}',
    parameters JSONB NOT NULL DEFAULT '{}',
    version VARCHAR(50) NOT NULL DEFAULT '1.0',
    is_active BOOLEAN DEFAULT TRUE,
    created_at TIMESTAMP WITH TIME ZONE DEFAULT NOW(),
    updated_at TIMESTAMP WITH TIME ZONE DEFAULT NOW()
);

CREATE INDEX idx_agents_model ON agents(model_id);
CREATE INDEX idx_agents_active ON agents(is_active);
```

**Exemplo de row:**
```json
{
  "id": "uuid-456",
  "name": "SweAgent-GPT4o-v1",
  "model_id": "uuid-123",
  "system_prompt": "You are an expert...",
  "tools": ["search", "edit", "run_test"],
  "policy_type": "react",
  "policy_config": {
    "max_steps": 50,
    "max_cost": 10.0
  },
  "parameters": {
    "temperature": 0.7,
    "seed": 42
  }
}
```

### 3. Runs Table

Armazena benchmark runs.

```sql
CREATE TABLE runs (
    id UUID PRIMARY KEY,
    agent_id UUID REFERENCES agents(id) ON DELETE RESTRICT,
    dataset VARCHAR(100) NOT NULL,
    dataset_version VARCHAR(50),
    status VARCHAR(50) NOT NULL DEFAULT 'pending',
    total_tasks INTEGER DEFAULT 0,
    completed_tasks INTEGER DEFAULT 0,
    passed_tasks INTEGER DEFAULT 0,
    failed_tasks INTEGER DEFAULT 0,
    error_tasks INTEGER DEFAULT 0,
    total_cost FLOAT DEFAULT 0.0,
    avg_duration FLOAT,
    started_at TIMESTAMP WITH TIME ZONE,
    completed_at TIMESTAMP WITH TIME ZONE,
    created_at TIMESTAMP WITH TIME ZONE DEFAULT NOW()
);

CREATE INDEX idx_runs_agent ON runs(agent_id);
CREATE INDEX idx_runs_status ON runs(status);
```

### 4. Task Executions Table

Armazena execução individual de cada task.

```sql
CREATE TABLE task_executions (
    id UUID PRIMARY KEY,
    run_id UUID REFERENCES runs(id) ON DELETE CASCADE,
    task_id VARCHAR(255) NOT NULL,
    status VARCHAR(50) NOT NULL,
    patch TEXT,
    test_results JSONB,
    cost FLOAT DEFAULT 0.0,
    duration FLOAT DEFAULT 0.0,
    steps_count INTEGER DEFAULT 0,
    error_message TEXT,
    started_at TIMESTAMP WITH TIME ZONE,
    completed_at TIMESTAMP WITH TIME ZONE,
    created_at TIMESTAMP WITH TIME ZONE DEFAULT NOW()
);

CREATE INDEX idx_executions_run ON task_executions(run_id);
CREATE INDEX idx_executions_task ON task_executions(task_id);
```

### 5. Execution Steps Table

Armazena cada step do agent (thought, action, observation).

```sql
CREATE TABLE execution_steps (
    id UUID PRIMARY KEY,
    execution_id UUID REFERENCES task_executions(id) ON DELETE CASCADE,
    step_number INTEGER NOT NULL,
    step_type VARCHAR(50) NOT NULL,
    action VARCHAR(100),
    input_data JSONB,
    output_data TEXT,
    created_at TIMESTAMP WITH TIME ZONE DEFAULT NOW()
);

CREATE INDEX idx_steps_execution ON execution_steps(execution_id, step_number);
```

**Exemplo de rows (trace completo):**
```json
[
  {
    "step_number": 1,
    "step_type": "thought",
    "input": "I need to find where the bug is",
    "output": null
  },
  {
    "step_number": 2,
    "step_type": "action",
    "action_name": "search_file",
    "input": "search_file 'error' main.py",
    "output": "Found in line 42"
  },
  {
    "step_number": 3,
    "step_type": "observation",
    "input": "Found in line 42",
    "output": null
  }
]
```

### 6. Leaderboard View (Materialized)

Para performance, criar view materializada.

```sql
CREATE MATERIALIZED VIEW leaderboard AS
SELECT 
    a.id as agent_id,
    a.name as agent_name,
    a.version as agent_version,
    m.name as model_name,
    r.dataset,
    COUNT(DISTINCT r.id) as total_runs,
    AVG(CAST(r.passed_tasks AS FLOAT) / NULLIF(r.total_tasks, 0)) as avg_pass_rate,
    AVG(r.total_cost) as avg_cost,
    AVG(r.avg_duration_seconds) as avg_duration,
    MAX(r.created_at) as last_run_at
FROM agents a
JOIN models m ON a.model_id = m.id
JOIN runs r ON a.id = r.agent_id
WHERE r.status = 'completed'
GROUP BY a.id, a.name, a.version, m.name, r.dataset;

CREATE UNIQUE INDEX idx_leaderboard ON leaderboard(agent_id, dataset);
```

## Relacionamentos

```
models (1) ──< (N) agents
agents (1) ──< (N) runs
runs (1) ──< (N) task_executions
task_executions (1) ──< (N) execution_steps
```

## Queries Comuns

### 1. Leaderboard (Top agents por dataset)

```sql
SELECT 
    agent_name,
    model_name,
    avg_pass_rate,
    avg_cost,
    avg_duration
FROM leaderboard
WHERE dataset = 'swe-bench-lite'
ORDER BY avg_pass_rate DESC, avg_cost ASC
LIMIT 10;
```

### 2. Run Details

```sql
SELECT 
    r.*,
    a.name as agent_name,
    m.name as model_name
FROM runs r
JOIN agents a ON r.agent_id = a.id
JOIN models m ON a.model_id = m.id
WHERE r.id = 'uuid-run-123';
```

### 3. Task Execution Trace

```sql
SELECT 
    step_number,
    step_type,
    action_name,
    input,
    output,
    duration_ms
FROM execution_steps
WHERE execution_id = 'uuid-exec-456'
ORDER BY step_number ASC;
```

### 4. Agent Performance Over Time

```sql
SELECT 
    DATE(r.created_at) as date,
    AVG(CAST(r.passed_tasks AS FLOAT) / r.total_tasks) as pass_rate
FROM runs r
WHERE r.agent_id = 'uuid-agent-789'
  AND r.status = 'completed'
GROUP BY DATE(r.created_at)
ORDER BY date DESC;
```

## Migrations (Alembic)

### Setup

```bash
# Inicializar Alembic
alembic init migrations

# Criar primeira migration
alembic revision --autogenerate -m "Initial schema"

# Aplicar migrations
alembic upgrade head
```

### Exemplo de Migration

```python
# migrations/versions/001_initial_schema.py

def upgrade():
    op.create_table(
        'models',
        sa.Column('id', sa.UUID(), nullable=False),
        sa.Column('name', sa.String(255), nullable=False),
        sa.Column('provider', sa.String(50), nullable=False),
        # ...
        sa.PrimaryKeyConstraint('id')
    )
    
def downgrade():
    op.drop_table('models')
```

## Backup & Recovery

### Backup Diário

```bash
# Backup completo
pg_dump -h localhost -U postgres agentbench > backup_$(date +%Y%m%d).sql

# Backup apenas schema
pg_dump -h localhost -U postgres --schema-only agentbench > schema.sql
```

### Restore

```bash
psql -h localhost -U postgres agentbench < backup_20260121.sql
```

## Pontos de Atenção

### 1. JSONB vs TEXT
- Usar JSONB para dados estruturados (capabilities, config)
- Usar TEXT para dados grandes (logs, patches)

### 2. Indexes
- Criar indexes em foreign keys
- Criar indexes em colunas de filtro comum (status, dataset)
- Evitar indexes em colunas de baixa cardinalidade

### 3. Partitioning
- Particionar `execution_steps` por `created_at` se crescer muito
- Particionar `task_executions` por `run_id`

### 4. Cascade Deletes
- `task_executions` CASCADE quando run é deletado
- `execution_steps` CASCADE quando execution é deletado
- `agents` RESTRICT quando model é deletado (não permitir)

## Melhorias Futuras

1. **Audit Log**: Tabela de audit para mudanças em agents/models
2. **User Management**: Tabela de users para multi-tenant
3. **Caching**: Redis cache para leaderboard
4. **Archiving**: Mover runs antigas para cold storage
