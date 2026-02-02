# Architecture Overview

## Visão Geral

Este projeto é uma **plataforma de benchmark para coding agents** que permite:

1. **Cadastrar modelos** (SaaS como OpenAI/Anthropic e locais como Ollama/vLLM)
2. **Criar agents** customizados com diferentes configurações
3. **Executar benchmarks** estilo SWE-bench em ambiente Docker isolado
4. **Visualizar resultados** em dashboard com leaderboard e traces detalhados

## Decisão Arquitetural: Dual-Engine Architecture

> **O sistema utiliza uma abordagem de Motor Duplo (Dual-Engine)**. Ele oferece uma implementação nativa simplificada para prototipagem rápida e a capacidade de delegar tarefas complexas para a engine oficial do **SWE-agent**.

### As Duas Engines:

1.  **Custom/Simple Engine (Nativa):**
    - ✅ **Flexibilidade**: Controle total sobre as tools e o ciclo de vida do agent.
    - ✅ **Leveza**: Ideal para testar novos modelos (Ollama, vLLM) e prompts sem a overhead do framework oficial.
    - ✅ **Customização**: Fácil de adicionar novas ferramentas específicas do seu projeto.

2.  **SWE-agent Engine (Integração Oficial):**
    - ✅ **Performance SOTA**: Utiliza a interface ACRE otimizada que garante altos pass-rates no SWE-bench.
    - ✅ **Pronta para Produção**: Benchmark robusto e validado pela comunidade.
    - ✅ **Padrão de Indústria**: Compatibilidade com o ecossistema original do SWE-agent.

- [x] **Model Registry**: Suporte para múltiplos providers e validação de conexão
- [x] **Agent Factory**: UI para criar/configurar agents com dual-engine
- [x] **Run Orchestrator**: Fila Celery para múltiplos benchmarks
- [x] **Dashboard**: Leaderboard dinâmico, drill-down em traces
- [x] **Database**: Persistência completa de runs, execuções e steps
- [ ] **Run Control**: Funcionalidade de parar/cancelar runs (Backlog)
- [ ] **Real WebSocket Push**: Transição de polling para push real (Backlog)

## Stack Tecnológica

### Backend
- **Python 3.11+**
- **FastAPI**: API REST
- **SQLAlchemy**: ORM (PostgreSQL/SQLite)
- **Celery + Redis**: Fila de jobs assíncronos
- **SWE-agent**: Agent framework (integrado como biblioteca)
- **Docker**: Sandboxing para execução segura

### Frontend
- **Astro 4.0**: Framework principal (SSG + Islands)
- **React 18**: Componentes interativos (islands)
- **TypeScript**: Type safety
- **TailwindCSS**: Styling
- **Recharts**: Gráficos e visualizações

### Infraestrutura
- **Docker Compose**: Desenvolvimento local
- **PostgreSQL**: Database principal
- **Redis**: Cache e message broker
- **Nginx**: Reverse proxy (produção)

## Componentes Principais

```
┌─────────────────────────────────────────────────────────────┐
│                    Frontend (Astro)                         │
│  • Model Registry UI                                        │
│  • Agent Builder                                            │
│  • Benchmark Runner                                         │
│  • Leaderboard & Results Dashboard                         │
└─────────────────────────────────────────────────────────────┘
                            │ HTTP/REST
                            ▼
┌─────────────────────────────────────────────────────────────┐
│                   Backend API (FastAPI)                     │
│  • /api/models     - CRUD de modelos                        │
│  • /api/agents     - CRUD de agents                         │
│  • /api/runs       - Criar e consultar runs                 │
│  • /api/leaderboard - Agregação de resultados               │
└─────────────────────────────────────────────────────────────┘
        │                           │                    │
        ▼                           ▼                    ▼
┌──────────────┐         ┌──────────────────┐    ┌──────────┐
│  PostgreSQL  │         │  Celery Worker   │    │  Redis   │
│              │         │  • Run executor  │    │  • Queue │
│  • models    │◄────────│  • SWE-agent     │───►│  • Cache │
│  • agents    │         │    integration   │    └──────────┘
│  • runs      │         │  • Docker mgmt   │
│  • results   │         └──────────────────┘
└──────────────┘                   │
                                   ▼
                        ┌──────────────────────┐
                        │   Docker Containers  │
                        │   • SWE-bench envs   │
                        │   • Isolated exec    │
                        └──────────────────────┘
```

## Fluxo de Dados (End-to-End)

### 1. Cadastro de Modelo
```
User → Frontend → POST /api/models → Backend valida → Salva no DB
                                    ↓
                            Testa conexão (ping API)
```

### 2. Criação de Agent
```
User → Frontend → POST /api/agents → Backend cria config → Salva no DB
                                    ↓
                            Valida model_id existe
```

### 3. Execução de Benchmark
```
User → Frontend → POST /api/runs → Backend cria job → Redis Queue
                                                      ↓
                                              Celery Worker
                                                      ↓
                                    ┌─────────────────────────────┐
                                    │ 1. Load agent config        │
                                    │ 2. Load SWE-bench tasks     │
                                    │ 3. For each task:           │
                                    │    • Spawn Docker           │
                                    │    • Run SWE-agent          │
                                    │    • Collect patch          │
                                    │    • Run tests              │
                                    │    • Save result            │
                                    └─────────────────────────────┘
                                                      ↓
                                              PostgreSQL (results)
```

### 4. Visualização de Resultados
```
User → Frontend → GET /api/runs/{id} → Backend query DB → Return JSON
                                                          ↓
                                                    Render dashboard
```

## Estrutura de Diretórios

```
agent-benchmark-platform/
├── docs/                          # Documentação (este arquivo)
│   ├── 00-ARCHITECTURE.md
│   ├── 01-MODEL-REGISTRY.md
│   ├── 02-AGENT-SYSTEM.md
│   ├── 03-RUNNER-EVALUATION.md
│   ├── 04-DATABASE-SCHEMA.md
│   ├── 05-API-ENDPOINTS.md
│   └── 06-DASHBOARD-UI.md
│
├── backend/                       # Backend Python
│   ├── app/
│   │   ├── api/                  # FastAPI routes & Error handling
│   │   ├── core/                 # Business logic
│   │   │   ├── providers/        # Model providers (OpenAI, Ollama, etc.)
│   │   │   ├── agents/           # Agent factory & logic
│   │   │   └── runner/           # Benchmark orchestration
│   │   ├── db/                   # Database models & Repositories
│   │   │   └── repositories/     # Data implementation
│   │   ├── schemas/              # Pydantic schemas
│   │   ├── services/             # Domain services
│   │   └── worker/               # Celery tasks
│   ├── tests/
│   └── pyproject.toml
│
├── frontend/                      # Frontend (Astro + Tauri)
│   ├── src/
│   │   ├── components/           # Astro & React components
│   │   ├── context/              # Style & Language providers
│   │   ├── islands/              # Interactive features (Islands)
│   │   ├── layouts/              # Main templates
│   │   ├── locales/              # i18n translations
│   │   ├── pages/                # Routes (index, models, agents, runs)
│   │   └── types/                # API & Local types
│   ├── src-tauri/                # Desktop backend
│   └── package.json
│
├── docker/                        # Docker configs
│   ├── docker-compose.yml
│   ├── backend.Dockerfile
│   └── frontend.Dockerfile
│
└── README.md
```

## Pontos de Atenção & Melhorias Sugeridas

### ✅ Decisões Corretas

1. **Reutilizar SWE-agent**: Evita reinventar ferramentas complexas
2. **Docker para sandboxing**: Segurança e reprodutibilidade
3. **Suporte multi-provider**: Flexibilidade para SaaS e local
4. **Celery para async**: Escalabilidade para múltiplos runs

### ⚠️ Pontos que Você Pode Ter Deixado Passar

#### 1. **Custos e Rate Limits**
- **Problema**: APIs SaaS têm limites de requisições e custos
- **Solução**: 
  - Adicionar tracking de custo por run
  - Implementar rate limiting no backend
  - Alertas quando custo exceder threshold

#### 2. **Reprodutibilidade**
- **Problema**: Modelos SaaS nem sempre são determinísticos
- **Solução**:
  - Sempre usar `seed` quando disponível
  - Salvar snapshot do modelo (versão exata)
  - Implementar pass@k (múltiplas execuções)

#### 3. **Timeout e Falhas**
- **Problema**: Agents podem travar ou loops infinitos
- **Solução**:
  - Timeout por task (ex: 10 min)
  - Circuit breaker para providers offline
  - Retry logic com backoff exponencial

#### 4. **Segurança**
- **Problema**: Agents executam código arbitrário
- **Solução**:
  - Docker com recursos limitados (CPU, RAM)
  - Network isolation (sem acesso externo)
  - Validação de patches antes de aplicar

#### 5. **Observabilidade**
- **Problema**: Difícil debugar quando agent falha
- **Solução**:
  - Logging estruturado (JSON)
  - Tracing distribuído (OpenTelemetry)
  - Salvar TODOS os steps (input/output)

#### 6. **Escalabilidade**
- **Problema**: Rodar 1000 tasks pode demorar horas
- **Solução**:
  - Paralelização (múltiplos workers)
  - Priorização de tasks (fáceis primeiro)
  - Cache de resultados (evitar re-runs)

#### 7. **Versionamento de Agents**
- **Problema**: Agent evolui, mas precisa comparar com versões antigas
- **Solução**:
  - Salvar snapshot completo do agent config
  - Versioning de prompts e tools
  - Leaderboard com filtro por versão

### 🚀 Melhorias Futuras (Backlog Prioritário)

1. **Run Control**: Implementar `POST /api/runs/{id}/cancel` para interromper tasks no Celery.
2. **True WebSocket**: Substituir o polling no backend por um sistema de eventos (Redis Pub/Sub).
3. **Multi-dataset**: Suportar HumanEval, MBPP além de SWE-bench.
4. **Custom benchmarks**: Usuário pode subir seus próprios tasks.
5. **A/B testing**: Comparar 2 agents lado-a-lado.
6. **Agent Testing UI**: Integrar o botão "Test Agent" para execuções rápidas.

## Próximos Passos

1. Validar a integração com o SWE-agent oficial em ambiente de produção.
2. Implementar controle de execução (Stop/Cancel).
3. Migrar agregação do Leaderboard para o Backend.
