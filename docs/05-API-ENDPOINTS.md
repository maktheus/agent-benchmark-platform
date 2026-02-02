# API Endpoints

## Objetivo

Definir todos os endpoints REST da API backend (FastAPI).

## Base URL

```
Development: http://localhost:8000/api
Production: https://api.agentbench.com/api
```

## Autenticação

```
Authorization: Bearer <jwt_token>
```

## Endpoints

### Models

#### `GET /api/models`
Lista todos os modelos cadastrados.

#### `POST /api/models`
Cadastra novo modelo.

#### `GET /api/models/{id}`
Detalhes de um modelo.

#### `PUT /api/models/{id}`
Atualiza modelo.

#### `DELETE /api/models/{id}`
Deleta modelo.

#### `POST /api/models/test-credentials`
Testa credenciais e lista modelos disponíveis no provider.

---

### Agents

#### `GET /api/tools`
Lista ferramentas disponíveis para os agents.

#### `GET /api/agents`
Lista agents.

#### `POST /api/agents`
Cria agent.

#### `GET /api/agents/{id}`
Detalhes de agent.

#### `PUT /api/agents/{id}`
Atualiza agent.

#### `DELETE /api/agents/{id}`
Deleta agent.

---

### Runs (Benchmark Executions)

#### `POST /api/runs`
Inicia novo benchmark run.

#### `GET /api/runs`
Lista histórico de runs.

#### `GET /api/runs/{id}`
Detalhes resumidos de um run.

#### `GET /api/runs/{id}/executions`
Lista todas as execuções de tasks (TaskExecutions) de um run específico.

---

### Executions

#### `GET /api/executions/{id}`
Detalhes técnicos de uma execução de task específica.

#### `GET /api/executions/{id}/steps`
Lista todos os steps (thought, action, observation) de uma execução.

---

### Real-time

#### `WS /ws/runs/{id}`
Stream de progresso em tempo real via WebSocket.

---

### 🚧 Em Desenvolvimento / Backlog

- **Run Cancellation**: Interrupção de runs em andamento (`POST /api/runs/{id}/cancel`).
- **Dedicated Leaderboard API**: Endpoint especializado para agregação backend (`/api/leaderboard`).
- **Agent Testing**: Interface para testes rápidos de uma única task (`POST /api/agents/{id}/test`).
- **Advanced Filtering**: Filtros avançados para runs e execuções no backend.
