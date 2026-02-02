# Backend Documentation

## Visão Geral

Esta pasta contém a documentação técnica completa do backend da plataforma Agent Benchmark.

## Documentos

### [01-STACK-ARCHITECTURE.md](./01-STACK-ARCHITECTURE.md)
**Stack tecnológica e decisões arquiteturais**

- Escolha de frameworks (FastAPI, SQLAlchemy, Celery)
- Justificativas técnicas
- Arquitetura em camadas
- Dependency management (Poetry)
- Testing strategy

### [02-COMMUNICATION-PATTERNS.md](./02-COMMUNICATION-PATTERNS.md)
**Padrões de comunicação entre componentes**

- Frontend ↔ Backend (REST + WebSocket)
- API ↔ Service ↔ Data layers
- Backend ↔ PostgreSQL
- Backend ↔ Redis (Cache + Pub/Sub)
- Backend ↔ Celery Workers
- Workers ↔ Docker
- Backend ↔ Model APIs
- Error handling & observability

### [03-PROJECT-STRUCTURE.md](./03-PROJECT-STRUCTURE.md)
**Estrutura completa de diretórios e arquivos**

- Árvore de diretórios detalhada
- Arquivos principais (main.py, config.py, etc.)
- Docker Compose setup
- Scripts de desenvolvimento
- Comandos úteis

## Documentação Relacionada

Para entender o sistema completo, consulte também:

- **[../docs/00-ARCHITECTURE.md](../docs/00-ARCHITECTURE.md)**: Visão geral da arquitetura
- **[../docs/01-MODEL-REGISTRY.md](../docs/01-MODEL-REGISTRY.md)**: Sistema de cadastro de modelos
- **[../docs/02-AGENT-SYSTEM.md](../docs/02-AGENT-SYSTEM.md)**: Sistema de agents
- **[../docs/03-RUNNER-EVALUATION.md](../docs/03-RUNNER-EVALUATION.md)**: Runner e avaliação
- **[../docs/04-DATABASE-SCHEMA.md](../docs/04-DATABASE-SCHEMA.md)**: Schema do banco de dados
- **[../docs/05-API-ENDPOINTS.md](../docs/05-API-ENDPOINTS.md)**: Endpoints da API

## Quick Start

```bash
# 1. Clone e setup
git clone <repo>
cd agent-benchmark-platform/backend
poetry install

# 2. Configure environment
cp .env.example .env
# Edite .env com suas API keys

# 3. Start services
docker-compose up -d postgres redis

# 4. Run migrations
poetry run alembic upgrade head

# 5. Start backend
poetry run uvicorn app.main:app --reload

# 6. Start worker (em outro terminal)
poetry run celery -A app.worker.celery_app worker --loglevel=info
```

## Contribuindo

Ao adicionar novas features:

1. Atualize a documentação relevante
2. Adicione testes (unit + integration)
3. Rode linters (black, ruff, mypy)
4. Crie migration se alterar DB schema
