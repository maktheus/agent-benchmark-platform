# Agent Benchmark Platform

## Visão Geral

Plataforma completa para benchmark de coding agents, permitindo cadastrar modelos (SaaS e locais), criar agents customizados, executar benchmarks estilo SWE-bench, e visualizar resultados em dashboard interativo.

## Stack Tecnológica

### Backend
- **FastAPI**: API REST + WebSocket
- **PostgreSQL**: Database principal
- **Celery + Redis**: Task queue e cache
- **SQLAlchemy**: ORM async
- **Docker**: Sandboxing para execução segura
- **Dual-Engine Architecture**: Custom/Simple Engine + SWE-agent Integration

### Frontend
- **Astro**: Framework principal (SSG + Islands)
- **React**: Componentes interativos (islands)
- **TailwindCSS**: Styling
- **Tauri**: Desktop app (opcional)
- **TypeScript**: Type safety

## Documentação

### 📚 Geral ([docs/](./docs/))
- [00-ARCHITECTURE.md](./docs/00-ARCHITECTURE.md) - Visão geral da arquitetura
- [01-MODEL-REGISTRY.md](./docs/01-MODEL-REGISTRY.md) - Sistema de cadastro de modelos
- [02-AGENT-SYSTEM.md](./docs/02-AGENT-SYSTEM.md) - Sistema de agents + SWE-agent
- [03-RUNNER-EVALUATION.md](./docs/03-RUNNER-EVALUATION.md) - Runner e avaliação
- [04-DATABASE-SCHEMA.md](./docs/04-DATABASE-SCHEMA.md) - Schema do banco de dados
- [05-API-ENDPOINTS.md](./docs/05-API-ENDPOINTS.md) - Endpoints da API
- [06-DASHBOARD-UI.md](./docs/06-DASHBOARD-UI.md) - Interface do usuário
- [07-TESTING-STRATEGY.md](./docs/07-TESTING-STRATEGY.md) - Estratégia de testes
- [08-CICD.md](./docs/08-CICD.md) - Pipeline e Automação
- [09-IMPLEMENTATION-PROMPTS.md](./docs/09-IMPLEMENTATION-PROMPTS.md) - Prompts para implementação do sistema

### 🔧 Backend ([backend/docs/](./backend/docs/))
- [README.md](./backend/docs/README.md) - Quick start
- [01-STACK-ARCHITECTURE.md](./backend/docs/01-STACK-ARCHITECTURE.md) - Stack e arquitetura
- [02-COMMUNICATION-PATTERNS.md](./backend/docs/02-COMMUNICATION-PATTERNS.md) - Padrões de comunicação
- [03-PROJECT-STRUCTURE.md](./backend/docs/03-PROJECT-STRUCTURE.md) - Estrutura de projeto

### 🎨 Frontend ([frontend/docs/](./frontend/docs/))
- [README.md](./frontend/docs/README.md) - Quick start
- [01-STACK-ARCHITECTURE.md](./frontend/docs/01-STACK-ARCHITECTURE.md) - Stack Astro + Tauri
- [02-COMMUNICATION.md](./frontend/docs/02-COMMUNICATION.md) - Frontend ↔ Backend
- [03-PROJECT-STRUCTURE.md](./frontend/docs/03-PROJECT-STRUCTURE.md) - Estrutura de projeto

## Quick Start

### Backend

```bash
cd backend

# Setup
poetry install
cp .env.example .env

# Start services
docker-compose up -d postgres redis

# Run migrations
poetry run alembic upgrade head

# Start backend
poetry run uvicorn app.main:app --reload

# Start worker (outro terminal)
poetry run celery -A app.worker.celery_app worker --loglevel=info
```

### Frontend

```bash
cd frontend

# Setup
npm install
cp .env.example .env

# Dev (web)
npm run dev

# Dev (desktop)
npm run tauri:dev

# Build
npm run build              # Web
npm run tauri:build        # Desktop
```

## Estrutura de Diretórios

```
agent-benchmark-platform/
├── docs/                   # Documentação geral
├── backend/               # Backend Python (FastAPI)
│   ├── app/
│   │   ├── api/          # API routes
│   │   ├── core/         # Business logic
│   │   ├── db/           # Database
│   │   ├── services/     # Services
│   │   └── worker/       # Celery tasks
│   ├── docs/             # Backend docs
│   ├── tests/            # Tests
│   └── pyproject.toml
├── frontend/              # Frontend (Astro + Tauri)
│   ├── src/
│   │   ├── pages/        # Rotas (SSG)
│   │   ├── islands/      # Componentes React
│   │   ├── components/   # Componentes Astro
│   │   └── lib/          # Utilities
│   ├── src-tauri/        # Tauri (Desktop)
│   ├── docs/             # Frontend docs
│   └── package.json
└── README.md
```

## Features Principais

### 1. Model Registry
- Cadastro de modelos SaaS (OpenAI, Anthropic)
- Cadastro de modelos locais (Ollama, vLLM)
- Detecção automática de capabilities
- Validação de conexão

### 2. Agent Builder
- Interface visual para criar agents (Planejado)
- Framework customizável de agents
- Customização de prompts e tools
- Versionamento de agents

### 3. Benchmark Runner
- Execução de benchmarks SWE-bench
- Paralelização de tasks
- Docker isolation
- Progress real-time via WebSocket
- Testes visuais automatizados (Paparazzi)

### 4. Dashboard
- Leaderboard comparativo
- Drill-down em traces
- Visualização de diffs
- Gráficos de performance

## Decisões Arquiteturais

### Por que Dual-Engine?
✅ **Custom Engine**: Flexibilidade total nas tools e prototipagem rápida.
✅ **SWE-agent Engine**: Performance SOTA e interface ACRE validada.
✅ Prompts desacoplados do provider.
✅ Controle fino sobre o sandbox Docker.

### Por que Astro?
✅ Performance (Zero JS por padrão)
✅ Perfeito para dashboards
✅ Islands Architecture
✅ SEO-friendly

### Por que Tauri?
✅ Desktop + Web (um código)
✅ Leve (~3MB vs ~120MB Electron)
✅ Seguro (Rust backend)
✅ Performance

## Testing

```bash
# Backend
cd backend
poetry run pytest --cov=app

# Frontend
cd frontend
npm test
npm run test:visual     # Paparazzi (Visual Regression)
npm run test:e2e
```

## Contribuindo

1. Leia a documentação relevante
2. Crie testes para novas features
3. Rode linters (black, ruff, mypy, prettier)
4. Crie migrations se alterar DB schema

## Roadmap

- [x] MVP: Model Registry + Agent Factory + Benchmark Runner
- [x] Dynamic Theming & Glassmorphism UI
- [x] i18n (EN/PT Support)
- [ ] Run Control (Stop/Cancel)
- [ ] Dedicated Leaderboard API
- [ ] Multi-dataset (HumanEval, MBPP)

## License

MIT
