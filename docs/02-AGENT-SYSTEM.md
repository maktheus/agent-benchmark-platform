# Agent System

## Objetivo

O **Agent System** é responsável por criar, configurar e gerenciar agents que executam tasks de coding. Ele integra com o **SWE-agent** existente e adiciona uma camada de abstração para suportar múltiplos modelos e configurações customizadas.

## Responsabilidades

1. **Agent Factory**: Criar agents a partir de configurações
2. **SWE-agent Integration**: Usar SWE-agent como engine, mas com configs customizadas
3. **Tool Management**: Definir quais tools o agent pode usar
4. **Policy Management**: Definir estratégia de execução (ReAct, Plan-Execute, etc.)
5. **CRUD**: Criar, listar, editar, deletar agents

## Estrutura de Pastas

```
└── prompts/                   # System prompts templates
    ├── base.txt
    ├── react.txt
    └── plan_execute.txt
```

## Estratégia de Implementação: Custom vs SWE-agent

Atualmente, o sistema suporta uma implementação simplificada (**SimpleAgent**), mas está preparado para integrar o **SWE-agent** como uma engine de alta performance.

### Comparação de Abordagens

| Característica | Custom Agent (SimpleAgent) | SWE-agent Integration |
| :--- | :--- | :--- |
| **Pass Rate (SOTA)** | Baixo (Baseline ReAct) | Alto (Tuned para SWE-bench) |
| **Flexibilidade** | 100% (Criação do zero) | Moderada (Interface ACRE padrão) |
| **Complexidade** | Simples (Docker nativo) | Alta (Dependências complexas) |
| **Propósito** | Testar novas ideias/arquiteturas | Benchmarks de produção / SOTA |

## Arquitetura de Motores (Engines)

O sistema utiliza um **AgentFactory** como ponto central de criação. Isso permite que a plataforma suporte múltiplos "motores" de execução de forma transparente para o usuário.

### 1. AgentFactory: O Mediador
Localizado em `backend/app/core/agents/factory.py`, o factory decide qual classe instanciar baseado na configuração do agent:

- Se `policy_type` for `simple`, `react`, ou `plan_execute`, ele utiliza a **Engine Nativa** (`SimpleAgent`).
- Se `policy_type` for `swe-agent`, ele utiliza o **SWEAgentEngine** (Adapter).

### 2. Custom Engine (Nativa)
Localizada em `backend/app/core/runner/agent_executor.py`, esta engine é usada para prototipagem. Ela implementa um loop ReAct simplificado que utiliza as `tools/` definidas em `backend/app/core/agents/tools/`.

### 3. SWE-agent Engine (Adapter)
Localizada em `backend/app/core/agents/swe_agent_engine.py`, esta engine atua como um wrapper (adapter) para a biblioteca oficial. 
- **Objetivo**: Traduzir as chamadas do nosso Benchmark Runner para os comandos internos do SWE-agent.
- **ACRE Interface**: Utiliza a infraestrutura de terminal otimizada do projeto original.

## O que falta para utilizar o SWE-agent?

Para integrar o benchmark real do SWE-agent, os seguintes passos são necessários:

1. **Dependency Integration**: Adicionar o `swe-agent` como dependência (via `pip` ou submódulo).
2. **ACRE Environment**: Sincronizar nosso `DockerManager` com o sistema de containers do SWE-agent.
3. **Model Adapter**: Mapear nosso `ModelRegistry` para os modelos do SWE-agent, permitindo usar Ollama/vLLM no SWE-agent original.
4. **Config Mapper**: Traduzir o `AgentConfig` (JSON no banco) para as configurações do SWE-agent.

## Agent Configuration Schema

```json
{
  "id": "uuid-agent-123",
  "name": "SweAgent-GPT4o-ReAct",
  "description": "Standard ReAct agent with GPT-4o",
  "model_id": "uuid-model-456",
  "system_prompt": "You are an expert software engineer...",
  "tools": [
    "search_codebase",
    "read_file",
    "write_file",
    "run_test",
    "search_web"
  ],
  "policy": {
    "type": "react",
    "max_steps": 50,
    "max_cost": 10.0,
    "timeout_seconds": 600
  },
  "parameters": {
    "temperature": 0.7,
    "top_p": 1.0,
    "seed": 42
  },
  "version": "1.0.0",
  "created_at": "2026-01-21T17:00:00Z"
}
```

## Agent Lifecycle

### 1. Criação (via UI ou API)

```
User → Frontend → POST /api/agents
                      ↓
                  Backend valida:
                  • model_id existe?
                  • tools são válidas?
                  • policy é suportada?
                      ↓
                  Salva no DB
                      ↓
                  Return agent_id
```

### 2. Execução (durante benchmark run)

```
Runner → AgentFactory.create(agent_config)
              ↓
         Carrega model via ModelProvider
              ↓
         Inicializa SWE-agent com:
         • Model wrapper
         • Tools selecionadas
         • System prompt
         • Policy loop
              ↓
         Return Agent instance
              ↓
         Agent.run(task) → executa no Docker
```

### 3. Versionamento

Quando agent é editado:
- **Opção A**: Criar nova versão (immutable)
- **Opção B**: Atualizar e invalidar runs antigas

**Decisão: Opção A** (melhor para reprodutibilidade)

## Tools System

### Tools Padrão (do SWE-agent)

| Tool | Descrição | Exemplo |
|------|-----------|---------|
| `search_dir` | Busca arquivos por nome | `search_dir "models.py"` |
| `search_file` | Busca string em arquivo | `search_file "def train" train.py` |
| `open` | Abre arquivo para leitura | `open src/main.py` |
| `edit` | Edita arquivo (replace) | `edit 10:20 < new code >` |
| `create` | Cria novo arquivo | `create test.py` |
| `submit` | Submete solução | `submit` |

### Custom Tools (que vamos adicionar)

| Tool | Descrição | Por que? |
|------|-----------|----------|
| `run_test` | Roda testes específicos | Feedback rápido |
| `search_web` | Busca docs online | Resolver dúvidas |
| `git_diff` | Mostra diff atual | Revisar mudanças |
| `lint` | Roda linter | Qualidade de código |

### Tool Interface

```python
class Tool(ABC):
    @abstractmethod
    def name(self) -> str:
        """Nome da tool (ex: 'run_test')."""
        
    @abstractmethod
    def description(self) -> str:
        """Descrição para o LLM entender quando usar."""
        
    @abstractmethod
    def parameters(self) -> Dict[str, Any]:
        """Schema dos parâmetros (JSON Schema)."""
        
    @abstractmethod
    def execute(self, **kwargs) -> str:
        """Executa a tool e retorna resultado."""
```

## Execution Policies

### 1. ReAct (Padrão do SWE-agent)

```
Loop:
  1. Thought: "I need to find where the bug is"
  2. Action: search_file "error" main.py
  3. Observation: "Found in line 42"
  4. Thought: "Now I'll fix it"
  5. Action: edit 42:42 < fixed code >
  6. Observation: "File edited"
  7. Action: submit
```

**Prós:**
- Simples e eficaz
- Funciona bem em SWE-bench

**Contras:**
- Pode ser ineficiente (muitos steps)

### 2. Plan-Execute

```
1. Planning Phase:
   Thought: "I'll first search, then edit, then test"
   Plan: [search_file, edit, run_test, submit]

2. Execution Phase:
   Execute step 1: search_file → result
   Execute step 2: edit → result
   Execute step 3: run_test → FAIL
   
3. Re-planning:
   Thought: "Test failed, need to debug"
   New Plan: [search_file, edit, run_test, submit]
```

**Prós:**
- Mais eficiente (menos LLM calls)

**Contras:**
- Mais complexo de implementar

### 3. Reflection (Self-Critique)

```
Loop:
  1. Generate solution
  2. Self-critique: "Is this correct?"
  3. If not satisfied, revise
  4. Submit
```

**Prós:**
- Melhor qualidade de código

**Contras:**
- Mais caro (mais LLM calls)

## Database Schema

```sql
CREATE TABLE agents (
    id UUID PRIMARY KEY,
    name VARCHAR(255) NOT NULL,
    description TEXT,
    model_id UUID REFERENCES models(id),
    system_prompt TEXT NOT NULL,
    tools JSONB NOT NULL,              -- ["search", "edit", ...]
    policy JSONB NOT NULL,             -- {"type": "react", "max_steps": 50}
    parameters JSONB,                  -- {"temperature": 0.7}
    version VARCHAR(50) DEFAULT '1.0.0',
    parent_id UUID REFERENCES agents(id),  -- Para versionamento
    created_at TIMESTAMP DEFAULT NOW(),
    updated_at TIMESTAMP DEFAULT NOW()
);
```

## API Endpoints

### `POST /api/agents`
Cria novo agent.

**Request:**
```json
{
  "name": "SweAgent-GPT4o",
  "model_id": "uuid-model-123",
  "system_prompt": "You are an expert...",
  "tools": ["search", "edit", "run_test"],
  "policy": {
    "type": "react",
    "max_steps": 50
  }
}
```

### `GET /api/agents`
Lista agents.

### `GET /api/agents/{id}`
Detalhes de um agent.

### `PUT /api/agents/{id}`
Atualiza agent (cria nova versão).

### `DELETE /api/agents/{id}`
Deleta agent (soft delete se tiver runs).

### `POST /api/agents/{id}/test`
Testa agent em task simples.

## UI Components

### Tela: Agent Builder

```
┌─────────────────────────────────────────────────────────┐
│ Create Agent                                            │
├─────────────────────────────────────────────────────────┤
│ Name: [SweAgent-GPT4o-v1                              ] │
│                                                         │
│ Model: [GPT-4o Production ▼]                            │
│                                                         │
│ System Prompt:                                          │
│ ┌─────────────────────────────────────────────────────┐ │
│ │ You are an expert software engineer tasked with     │ │
│ │ fixing bugs in Python codebases. Always:            │ │
│ │ 1. Search for relevant code first                   │ │
│ │ 2. Read files carefully                             │ │
│ │ 3. Make minimal changes                             │ │
│ │ 4. Test your changes                                │ │
│ └─────────────────────────────────────────────────────┘ │
│                                                         │
│ Tools:                                                  │
│ ☑ Search Codebase     ☑ Read File                      │
│ ☑ Edit File           ☑ Run Tests                      │
│ ☐ Search Web          ☐ Git Diff                       │
│                                                         │
│ Execution Policy: [ReAct ▼]                             │
│ Max Steps: [50]                                         │
│ Max Cost: [$10.00]                                      │
│ Timeout: [600] seconds                                  │
│                                                         │
│ Parameters:                                             │
│ Temperature: [0.7]  Top-p: [1.0]  Seed: [42]           │
│                                                         │
│ [Test Agent] [Cancel] [Save]                            │
└─────────────────────────────────────────────────────────┘
```

### Modal: Test Agent (🚧 Backlog)

```
┌─────────────────────────────────────────┐
│ Test Agent                              │
├─────────────────────────────────────────┤
│ Select a simple task to test:           │
│                                         │
│ ○ Fix typo in docstring                │
│ ● Add missing import                   │
│ ○ Rename variable                      │
│                                         │
│ [Run Test]                              │
│                                         │
│ Status: Running... (Step 3/50)          │
│ ┌─────────────────────────────────────┐ │
│ │ Thought: I need to find the file    │ │
│ │ Action: search_dir "main.py"        │ │
│ │ Observation: Found in src/main.py   │ │
│ └─────────────────────────────────────┘ │
│                                         │
│ [Close]                                 │
└─────────────────────────────────────────┘
```

## Pontos de Atenção

### 1. Prompt Engineering
- System prompts são CRÍTICOS para performance
- Testar variações e medir impacto
- Versionar prompts junto com agents

### 2. Tool Overload
- Muitas tools confundem o LLM
- Começar com mínimo necessário
- Adicionar tools incrementalmente

### 3. Cost Control
- `max_cost` deve ser hard limit
- Parar execução se exceder
- Alertar usuário antes de rodar

### 4. Debugging
- Salvar TODOS os steps (thought, action, observation)
- Permitir replay de execuções
- Highlight onde agent falhou

## Como construir seu Agent do Zero (from scratch)

A plataforma foi desenhada para ser extensível. Siga estes passos para criar e testar seu próprio agent:

### 1. Crie sua classe de Agent
No diretório `backend/app/core/agents/`, crie um arquivo para seu agent (ex: `my_custom_agent.py`):

```python
class MyCustomAgent:
    def __init__(self, provider, system_prompt, tools, **kwargs):
        self.provider = provider
        self.system_prompt = system_prompt
        # Inicialize seu loop ou lógica customizada aqui
        
    async def run(self, task, model, container):
        # Implemente seu loop de pensamento/ação aqui
        # Retorne um dicionário com: steps, total_cost, duration, patch
        pass
```

### 2. Registre no AgentFactory
Atualmente, o sistema utiliza o `SimpleAgent` por padrão. Para suportar múltiplos tipos, estamos implementando um `AgentFactory`:

```python
# Em backend/app/core/agents/factory.py
class AgentFactory:
    @staticmethod
    def create(engine_type: str, **kwargs):
        if engine_type == "simple":
            return SimpleAgent(**kwargs)
        elif engine_type == "swe-agent":
            return SWEAgentEngine(**kwargs)
        elif engine_type == "custom":
            return MyCustomAgent(**kwargs)
```

### 3. Configure via API/UI
Ao criar um agent via `POST /api/agents`, você poderá especificar a `engine_type`. O benchmark runner utilizará a engine correspondente para executar as tasks.

## Por que o SWE-agent ja é bem estruturado?

O **SWE-agent** é excelente porque o seu **ACRE (Agent-Computer Interface)** transforma o terminal em uma interface otimizada para LLMs (com paginação, busca semântica, etc.). 

**Nossa recomendação:**
- Se o seu objetivo é **pesquisa de novos loops de raciocínio (ex: Plan-Execute)**: Comece "do zero" usando nossa estrutura customizada. É mais leve e fácil de debugar.
- Se o seu objetivo é **performance máxima em SOTA**: Use o SWE-agent como engine. Ele já resolve os problemas mundanos de manipulação de arquivos e foca no problema.

**Melhor abordagem:** Pivotar a *infraestrutura* para suportar o SWE-agent como Engine, mas manter o sistema aberto para o seu próprio código "do zero".
