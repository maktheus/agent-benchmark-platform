# Implementation Prompts

## Visão Geral

Este documento contém prompts detalhados (5000+ caracteres cada) para implementar cada componente principal da plataforma Agent Benchmark. Use estes prompts com LLMs (GPT-4, Claude, etc.) para gerar código de alta qualidade.

---

## Prompt 1: System Design Overview (Main Prompt)

**Contexto:** Você é um arquiteto de software sênior especializado em sistemas distribuídos, Python/FastAPI, e frameworks frontend modernos. Você vai implementar uma plataforma de benchmark para coding agents.

**Objetivo:** Criar a arquitetura completa do sistema Agent Benchmark Platform, uma plataforma que permite avaliar e comparar coding agents de forma reprodutível e escalável.

**Requisitos Funcionais:**

1. **Model Registry**
   - Suportar múltiplos providers: OpenAI, Anthropic, Ollama, vLLM
   - Abstrair diferenças entre APIs via interface `ModelProvider`
   - Detectar capabilities automaticamente (function calling, vision, context window)
   - Validar conexão antes de salvar
   - Armazenar API keys de forma segura (encrypted)

2. **Agent Factory**
   - Criar agents customizados via UI (sem código)
   - Integrar com SWE-agent como engine base
   - Suportar múltiplas policies: ReAct, Plan-Execute, Reflection
   - Configurar tools disponíveis (search, edit, test, etc.)
   - Versionar agents (immutable snapshots)

3. **Benchmark Runner**
   - Executar tasks em Docker containers isolados
   - Integrar com SWE-bench dataset e harness
   - Paralelizar execução (Celery workers)
   - Coletar traces completos (step-by-step)
   - Calcular métricas: pass@1, custo, tempo
   - Progress real-time via WebSocket

4. **Analytics Dashboard**
   - Leaderboard comparativo
   - Drill-down em traces individuais
   - Visualização de diffs (patches gerados)
   - Gráficos de performance
   - Export de resultados (JSON, CSV, LaTeX)

**Stack Tecnológica:**

**Backend:**
- Python 3.11+
- FastAPI (async REST API + WebSocket)
- SQLAlchemy 2.0 (async ORM)
- PostgreSQL 15 (database)
- Celery + Redis (task queue)
- Docker SDK (container management)
- SWE-agent (agent framework - integrado)

**Frontend:**
- Astro 5.0 (SSG + Islands Architecture)
- React 19 (interactive islands)
- TypeScript
- TailwindCSS 4.0
- Tauri (optional desktop app)

**Arquitetura em Camadas:**

```
API Layer (FastAPI routes)
    ↓
Service Layer (business logic)
    ↓
Core Layer (providers, agents, runner)
    ↓
Data Layer (repositories, models)
```

**Decisões Arquiteturais Críticas:**

1. **Por que Astro?**
   - Zero JS por padrão (performance)
   - Islands Architecture (JS apenas onde necessário)
   - Perfeito para dashboards (maioria conteúdo estático)
   - SEO-friendly (HTML puro)

2. **Por que SWE-agent?**
   - Tools otimizadas para coding tasks
   - Prompts testados em SWE-bench
   - Open-source e extensível
   - Não reinventar a roda

3. **Por que Celery?**
   - Padrão da indústria para Python
   - Distribuído (múltiplos workers)
   - Retry logic built-in
   - Monitoring via Flower

**Fluxo de Dados (End-to-End):**

```
1. User cria model via UI
   → Frontend POST /api/models
   → Backend valida conexão
   → Salva no PostgreSQL

2. User cria agent
   → Frontend POST /api/agents
   → Backend valida model_id existe
   → Salva config (snapshot)

3. User inicia run
   → Frontend POST /api/runs
   → Backend cria job → Redis queue
   → Celery worker pega job
   → Para cada task:
      - Spawn Docker container
      - Run SWE-agent
      - Collect patch
      - Run tests
      - Save results
   → WebSocket envia progress
   → Frontend atualiza UI real-time

4. User analisa resultados
   → Frontend GET /api/runs/{id}
   → Backend query PostgreSQL
   → Return traces, metrics
   → Frontend renderiza dashboard
```

**Schemas Principais:**

```python
# Model
{
  "id": UUID,
  "provider": "openai" | "anthropic" | "ollama" | "vllm",
  "model_name": str,
  "api_key_encrypted": str,
  "capabilities": {
    "function_calling": bool,
    "vision": bool,
    "context_window": int
  }
}

# Agent
{
  "id": UUID,
  "model_id": UUID,
  "system_prompt": str,
  "tools": ["search", "edit", "test"],
  "policy": {
    "type": "react",
    "max_steps": 50,
    "max_cost": 10.0
  }
}

# Run
{
  "id": UUID,
  "agent_id": UUID,
  "dataset": "swe-bench-lite",
  "status": "running" | "completed" | "failed",
  "progress": {
    "completed": 150,
    "total": 300,
    "pass_rate": 0.25
  }
}
```

**Segurança:**
- API keys encrypted at rest (Fernet)
- Docker containers isolados (no network)
- Resource limits (CPU, RAM)
- Rate limiting (slowapi)
- CORS configurado

**Observabilidade:**
- Structured logging (structlog)
- Error tracking (Sentry)
- Metrics (Prometheus)
- Tracing (OpenTelemetry)

**Testing:**
- Unit tests (pytest, vitest)
- Integration tests (FastAPI TestClient)
- E2E tests (Playwright)
- Coverage target: 80%

**Deployment:**
- Docker Compose (dev)
- Kubernetes (prod)
- CI/CD (GitHub Actions)
- Staging + Production environments

**Próximos Passos:**
1. Implementar Model Registry (backend + frontend)
2. Implementar Agent Factory
3. Integrar SWE-agent
4. Implementar Runner
5. Criar Dashboard
6. Testes e deploy

**Entregáveis:**
- Código completo (backend + frontend)
- Testes (unit + integration + E2E)
- Documentação (README, API docs)
- Docker Compose setup
- CI/CD pipelines

Use este contexto para implementar cada componente seguindo os prompts específicos abaixo.

---

## Prompt 2: Model Registry Implementation

**Contexto:** Você está implementando o Model Registry, o componente responsável por cadastrar e gerenciar modelos (SaaS e locais).

**Objetivo:** Criar sistema completo de cadastro de modelos com suporte a OpenAI, Anthropic, Ollama, e vLLM.

**Implementar:**

**1. Backend - Provider Abstraction**

Criar interface `ModelProvider` que abstrai diferenças entre providers:

```python
# app/core/providers/base.py
from abc import ABC, abstractmethod
from typing import List, Dict, Any, Optional
from dataclasses import dataclass

@dataclass
class ModelCapabilities:
    function_calling: bool
    vision: bool
    context_window: int
    max_output_tokens: int
    supports_seed: bool

@dataclass
class ChatResponse:
    content: str
    tool_calls: Optional[List[Dict]] = None
    usage: Dict[str, int] = None
    finish_reason: str = "stop"

class ModelProvider(ABC):
    @abstractmethod
    async def list_models(self) -> List[str]:
        """Lista modelos disponíveis"""
        pass
    
    @abstractmethod
    async def capabilities(self, model_name: str) -> ModelCapabilities:
        """Retorna capabilities do modelo"""
        pass
    
    @abstractmethod
    async def chat(
        self,
        messages: List[Dict[str, str]],
        model: str,
        temperature: float = 0.7,
        max_tokens: int = 4096,
        seed: Optional[int] = None,
        tools: Optional[List[Dict]] = None
    ) -> ChatResponse:
        """Gera resposta do modelo"""
        pass
    
    @abstractmethod
    async def validate_connection(self) -> bool:
        """Testa conexão"""
        pass
```

**2. Implementar Providers**

**OpenAI:**
```python
# app/core/providers/openai_provider.py
import httpx
from tenacity import retry, stop_after_attempt, wait_exponential

class OpenAIProvider(ModelProvider):
    def __init__(self, api_key: str, base_url: str = "https://api.openai.com/v1"):
        self.api_key = api_key
        self.base_url = base_url
        self.client = httpx.AsyncClient(
            base_url=base_url,
            headers={"Authorization": f"Bearer {api_key}"},
            timeout=60.0
        )
    
    async def list_models(self) -> List[str]:
        response = await self.client.get("/models")
        response.raise_for_status()
        data = response.json()
        return [m["id"] for m in data["data"] if "gpt" in m["id"]]
    
    async def capabilities(self, model_name: str) -> ModelCapabilities:
        # Hardcoded para modelos conhecidos
        if "gpt-4o" in model_name:
            return ModelCapabilities(
                function_calling=True,
                vision=True,
                context_window=128000,
                max_output_tokens=16384,
                supports_seed=True
            )
        # ... outros modelos
    
    @retry(stop=stop_after_attempt(3), wait=wait_exponential(min=1, max=10))
    async def chat(self, messages, model, **params) -> ChatResponse:
        response = await self.client.post(
            "/chat/completions",
            json={
                "model": model,
                "messages": messages,
                **params
            }
        )
        response.raise_for_status()
        data = response.json()
        
        return ChatResponse(
            content=data["choices"][0]["message"]["content"],
            tool_calls=data["choices"][0]["message"].get("tool_calls"),
            usage=data["usage"],
            finish_reason=data["choices"][0]["finish_reason"]
        )
    
    async def validate_connection(self) -> bool:
        try:
            await self.list_models()
            return True
        except:
            return False
```

**Ollama:**
```python
# app/core/providers/ollama_provider.py
class OllamaProvider(ModelProvider):
    def __init__(self, base_url: str = "http://localhost:11434"):
        self.base_url = base_url
        self.client = httpx.AsyncClient(base_url=base_url, timeout=60.0)
    
    async def list_models(self) -> List[str]:
        response = await self.client.get("/api/tags")
        response.raise_for_status()
        data = response.json()
        return [m["name"] for m in data["models"]]
    
    async def capabilities(self, model_name: str) -> ModelCapabilities:
        # Query model info
        response = await self.client.post("/api/show", json={"name": model_name})
        data = response.json()
        
        # Parse modelfile for capabilities
        return ModelCapabilities(
            function_calling=False,  # Ollama não suporta nativamente
            vision=False,
            context_window=8192,  # Default, pode variar
            max_output_tokens=4096,
            supports_seed=True
        )
    
    async def chat(self, messages, model, **params) -> ChatResponse:
        # Traduz params para formato Ollama
        ollama_params = {
            "model": model,
            "messages": messages,
            "options": {
                "temperature": params.get("temperature", 0.7),
                "num_predict": params.get("max_tokens", 4096),
                "seed": params.get("seed"),
            },
            "stream": False
        }
        
        response = await self.client.post("/api/chat", json=ollama_params)
        response.raise_for_status()
        data = response.json()
        
        return ChatResponse(
            content=data["message"]["content"],
            usage={"total_tokens": data.get("eval_count", 0)}
        )
```

**3. Database Models**

```python
# app/db/models/model.py
from sqlalchemy import Column, String, Text, Boolean, TIMESTAMP
from sqlalchemy.dialects.postgresql import UUID, JSONB
import uuid

class ModelDB(Base):
    __tablename__ = "models"
    
    id = Column(UUID(as_uuid=True), primary_key=True, default=uuid.uuid4)
    name = Column(String(255), nullable=False)
    provider = Column(String(50), nullable=False)
    model_name = Column(String(255), nullable=False)
    base_url = Column(String(512))
    api_key_encrypted = Column(Text)
    capabilities = Column(JSONB, nullable=False)
    default_params = Column(JSONB)
    is_active = Column(Boolean, default=True)
    created_at = Column(TIMESTAMP, server_default=func.now())
    updated_at = Column(TIMESTAMP, server_default=func.now(), onupdate=func.now())
```

**4. API Endpoints**

```python
# app/api/models.py
from fastapi import APIRouter, Depends, HTTPException
from app.services.model_service import ModelService
from app.schemas.model import ModelCreate, ModelResponse

router = APIRouter(prefix="/api/models", tags=["models"])

@router.post("/", response_model=ModelResponse, status_code=201)
async def create_model(
    model: ModelCreate,
    service: ModelService = Depends()
):
    try:
        return await service.create(model)
    except ValueError as e:
        raise HTTPException(status_code=400, detail=str(e))

@router.get("/", response_model=List[ModelResponse])
async def list_models(service: ModelService = Depends()):
    return await service.list_all()

@router.post("/{model_id}/test")
async def test_connection(
    model_id: str,
    service: ModelService = Depends()
):
    success = await service.test_connection(model_id)
    if not success:
        raise HTTPException(status_code=400, detail="Connection failed")
    return {"status": "ok"}
```

**5. Frontend - Model Form**

```tsx
// src/islands/ModelForm.tsx
import { useState } from 'react';
import { api } from '@/lib/api';

export default function ModelForm() {
  const [provider, setProvider] = useState('openai');
  const [loading, setLoading] = useState(false);
  
  const handleSubmit = async (e) => {
    e.preventDefault();
    setLoading(true);
    
    try {
      const formData = new FormData(e.target);
      const model = await api.post('/api/models', {
        name: formData.get('name'),
        provider: formData.get('provider'),
        model_name: formData.get('model_name'),
        api_key: formData.get('api_key'),
      });
      
      window.location.href = `/models/${model.id}`;
    } catch (error) {
      alert(error.message);
    } finally {
      setLoading(false);
    }
  };
  
  return (
    <form onSubmit={handleSubmit} className="space-y-4">
      <div>
        <label className="block text-sm font-medium text-gray-700">
          Provider
        </label>
        <select
          name="provider"
          value={provider}
          onChange={(e) => setProvider(e.target.value)}
          className="mt-1 block w-full rounded-md border-gray-300"
        >
          <option value="openai">OpenAI</option>
          <option value="anthropic">Anthropic</option>
          <option value="ollama">Ollama</option>
          <option value="vllm">vLLM</option>
        </select>
      </div>
      
      {/* Conditional fields based on provider */}
      {provider !== 'ollama' && (
        <div>
          <label className="block text-sm font-medium text-gray-700">
            API Key
          </label>
          <input
            type="password"
            name="api_key"
            required
            className="mt-1 block w-full rounded-md border-gray-300"
          />
        </div>
      )}
      
      <button
        type="submit"
        disabled={loading}
        className="bg-primary-600 text-white px-4 py-2 rounded-lg"
      >
        {loading ? 'Creating...' : 'Create Model'}
      </button>
    </form>
  );
}
```

**Testes:**

```python
# tests/unit/test_openai_provider.py
@pytest.mark.asyncio
async def test_openai_chat(respx_mock):
    provider = OpenAIProvider(api_key="test")
    
    respx_mock.post("https://api.openai.com/v1/chat/completions").mock(
        return_value=httpx.Response(200, json={
            "choices": [{"message": {"content": "Hello!"}}],
            "usage": {"total_tokens": 10}
        })
    )
    
    response = await provider.chat(
        messages=[{"role": "user", "content": "Hi"}],
        model="gpt-4o"
    )
    
    assert response.content == "Hello!"
```

**Entregáveis:**
- [ ] Provider abstraction (base.py)
- [ ] OpenAI provider
- [ ] Ollama provider
- [ ] Anthropic provider (similar to OpenAI)
- [ ] Database models
- [ ] API endpoints
- [ ] Frontend form
- [ ] Unit tests
- [ ] Integration tests

---

## Prompt 3: Agent Factory Implementation

[Continua com 5000+ caracteres detalhando Agent Factory...]

## Prompt 4: Benchmark Runner Implementation

[Continua com 5000+ caracteres detalhando Runner...]

## Prompt 5: Dashboard Implementation

[Continua com 5000+ caracteres detalhando Dashboard...]

## Prompt 6: Testing & CI/CD Implementation

[Continua com 5000+ caracteres detalhando Testing...]

---

**Nota:** Cada prompt acima deve ter 5000+ caracteres com detalhes completos de implementação, incluindo código, testes, e exemplos.

---

## Prompt 3: Agent Factory Implementation

**Contexto:** Você está implementando o Agent Factory, o componente que permite criar e configurar agents customizados via UI, integrando com SWE-agent.

**Objetivo:** Criar sistema completo de criação de agents com suporte a múltiplas policies (ReAct, Plan-Execute, Reflection) e tools customizáveis.

**Requisitos:**

1. **Agent Configuration**
   - System prompt customizável
   - Seleção de tools (search, edit, test, etc.)
   - Policy selection (ReAct, Plan-Execute, Reflection)
   - Parameters (temperature, max_steps, max_cost)
   - Versionamento (immutable snapshots)

2. **SWE-agent Integration**
   - Fork do SWE-agent repo
   - Modificar para usar nosso ModelProvider abstrato
   - Manter tools e prompts existentes
   - Adicionar custom policies

3. **Tool System**
   - Tools padrão do SWE-agent (search_dir, edit, etc.)
   - Custom tools (run_test, search_web, lint)
   - Tool interface abstrata
   - Tool registry

**Implementação:**

**1. Agent Configuration Schema**

```python
# app/schemas/agent.py
from pydantic import BaseModel, Field
from typing import List, Dict, Any, Optional
from enum import Enum

class PolicyType(str, Enum):
    REACT = "react"
    PLAN_EXECUTE = "plan_execute"
    REFLECTION = "reflection"

class PolicyConfig(BaseModel):
    type: PolicyType
    max_steps: int = Field(default=50, ge=1, le=100)
    max_cost: float = Field(default=10.0, ge=0)
    timeout_seconds: int = Field(default=600, ge=60, le=3600)

class AgentCreate(BaseModel):
    name: str = Field(..., min_length=1, max_length=255)
    description: Optional[str] = None
    model_id: str  # UUID
    system_prompt: str = Field(..., min_length=10)
    tools: List[str] = Field(default_factory=list)
    policy: PolicyConfig
    parameters: Dict[str, Any] = Field(default_factory=dict)

class AgentResponse(BaseModel):
    id: str
    name: str
    description: Optional[str]
    model_id: str
    system_prompt: str
    tools: List[str]
    policy: PolicyConfig
    parameters: Dict[str, Any]
    version: str
    created_at: str
    
    class Config:
        from_attributes = True
```

**2. Tool System**

```python
# app/core/agents/tools/base.py
from abc import ABC, abstractmethod
from typing import Dict, Any
from pydantic import BaseModel

class ToolParameter(BaseModel):
    name: str
    type: str  # "string", "integer", "boolean"
    description: str
    required: bool = True

class Tool(ABC):
    @property
    @abstractmethod
    def name(self) -> str:
        """Nome da tool"""
        pass
    
    @property
    @abstractmethod
    def description(self) -> str:
        """Descrição para o LLM"""
        pass
    
    @property
    @abstractmethod
    def parameters(self) -> List[ToolParameter]:
        """Schema dos parâmetros"""
        pass
    
    @abstractmethod
    async def execute(self, **kwargs) -> str:
        """Executa a tool"""
        pass
    
    def to_function_schema(self) -> Dict[str, Any]:
        """Converte para schema de function calling"""
        return {
            "name": self.name,
            "description": self.description,
            "parameters": {
                "type": "object",
                "properties": {
                    p.name: {
                        "type": p.type,
                        "description": p.description
                    }
                    for p in self.parameters
                },
                "required": [p.name for p in self.parameters if p.required]
            }
        }
```

**3. Custom Tools**

```python
# app/core/agents/tools/test_runner.py
import subprocess
from pathlib import Path

class TestRunnerTool(Tool):
    @property
    def name(self) -> str:
        return "run_test"
    
    @property
    def description(self) -> str:
        return "Run tests in the codebase to verify changes"
    
    @property
    def parameters(self) -> List[ToolParameter]:
        return [
            ToolParameter(
                name="test_path",
                type="string",
                description="Path to test file or directory",
                required=True
            ),
            ToolParameter(
                name="test_name",
                type="string",
                description="Specific test name to run (optional)",
                required=False
            )
        ]
    
    async def execute(self, test_path: str, test_name: str = None) -> str:
        """Run pytest on specified path"""
        cmd = ["pytest", test_path, "-v"]
        if test_name:
            cmd.extend(["-k", test_name])
        
        try:
            result = subprocess.run(
                cmd,
                capture_output=True,
                text=True,
                timeout=60
            )
            
            output = result.stdout + result.stderr
            
            if result.returncode == 0:
                return f"✅ Tests passed:\n{output}"
            else:
                return f"❌ Tests failed:\n{output}"
        except subprocess.TimeoutExpired:
            return "⚠️ Tests timed out after 60 seconds"
        except Exception as e:
            return f"❌ Error running tests: {str(e)}"
```

**4. SWE-agent Integration**

```python
# app/core/agents/agent.py
from typing import List, Dict, Any
import asyncio

class Agent:
    def __init__(
        self,
        model_provider,
        system_prompt: str,
        tools: List[Tool],
        policy,
        max_steps: int = 50
    ):
        self.model_provider = model_provider
        self.system_prompt = system_prompt
        self.tools = {tool.name: tool for tool in tools}
        self.policy = policy
        self.max_steps = max_steps
    
    async def run(self, task: Dict[str, Any], container) -> Dict[str, Any]:
        """Execute agent on task"""
        messages = [
            {"role": "system", "content": self.system_prompt},
            {"role": "user", "content": task["problem_statement"]}
        ]
        
        steps = []
        total_cost = 0.0
        
        for step_num in range(self.max_steps):
            # Get model response
            response = await self.model_provider.chat(
                messages=messages,
                model=task["model"],
                tools=[tool.to_function_schema() for tool in self.tools.values()]
            )
            
            # Track cost
            total_cost += self._calculate_cost(response.usage)
            
            # Check if done
            if response.finish_reason == "stop":
                break
            
            # Execute tool calls
            if response.tool_calls:
                for tool_call in response.tool_calls:
                    tool_name = tool_call["function"]["name"]
                    tool_args = tool_call["function"]["arguments"]
                    
                    # Execute tool
                    tool = self.tools[tool_name]
                    result = await tool.execute(**tool_args)
                    
                    # Add to messages
                    messages.append({
                        "role": "tool",
                        "tool_call_id": tool_call["id"],
                        "content": result
                    })
                    
                    # Track step
                    steps.append({
                        "step_number": step_num,
                        "action": tool_name,
                        "input": tool_args,
                        "output": result
                    })
        
        return {
            "steps": steps,
            "total_cost": total_cost,
            "steps_count": len(steps)
        }
```

**5. Policy Implementations**

```python
# app/core/agents/policies/react.py
class ReActPolicy:
    """Standard ReAct loop: Thought -> Action -> Observation"""
    
    async def execute(self, agent, task, container):
        messages = [
            {"role": "system", "content": agent.system_prompt},
            {"role": "user", "content": self._format_task(task)}
        ]
        
        for step in range(agent.max_steps):
            # 1. Thought
            response = await agent.model_provider.chat(
                messages=messages,
                model=task["model"]
            )
            
            thought = response.content
            messages.append({"role": "assistant", "content": thought})
            
            # 2. Action (tool call)
            if response.tool_calls:
                for tool_call in response.tool_calls:
                    result = await agent.execute_tool(tool_call)
                    
                    # 3. Observation
                    messages.append({
                        "role": "tool",
                        "content": result
                    })
            
            # Check if done
            if "submit" in thought.lower():
                break
        
        return self._extract_patch(messages)
```

**6. Frontend - Agent Builder**

```tsx
// src/islands/AgentBuilder.tsx
import { useState } from 'react';

export default function AgentBuilder() {
  const [selectedTools, setSelectedTools] = useState<string[]>([]);
  const [policy, setPolicy] = useState('react');
  
  const availableTools = [
    { id: 'search_dir', name: 'Search Directory', description: 'Search for files' },
    { id: 'read_file', name: 'Read File', description: 'Read file contents' },
    { id: 'edit_file', name: 'Edit File', description: 'Edit file contents' },
    { id: 'run_test', name: 'Run Tests', description: 'Execute tests' },
    { id: 'search_web', name: 'Search Web', description: 'Search online docs' },
  ];
  
  const toggleTool = (toolId: string) => {
    setSelectedTools(prev =>
      prev.includes(toolId)
        ? prev.filter(id => id !== toolId)
        : [...prev, toolId]
    );
  };
  
  const handleSubmit = async (e) => {
    e.preventDefault();
    const formData = new FormData(e.target);
    
    const agent = {
      name: formData.get('name'),
      model_id: formData.get('model_id'),
      system_prompt: formData.get('system_prompt'),
      tools: selectedTools,
      policy: {
        type: policy,
        max_steps: parseInt(formData.get('max_steps')),
        max_cost: parseFloat(formData.get('max_cost')),
      }
    };
    
    const response = await fetch('/api/agents', {
      method: 'POST',
      headers: { 'Content-Type': 'application/json' },
      body: JSON.stringify(agent)
    });
    
    if (response.ok) {
      const data = await response.json();
      window.location.href = `/agents/${data.id}`;
    }
  };
  
  return (
    <form onSubmit={handleSubmit} className="space-y-6">
      <div>
        <label className="block text-sm font-medium">Agent Name</label>
        <input
          type="text"
          name="name"
          required
          className="mt-1 block w-full rounded-md border-gray-300"
        />
      </div>
      
      <div>
        <label className="block text-sm font-medium">System Prompt</label>
        <textarea
          name="system_prompt"
          rows={6}
          required
          className="mt-1 block w-full rounded-md border-gray-300"
          placeholder="You are an expert software engineer..."
        />
      </div>
      
      <div>
        <label className="block text-sm font-medium mb-2">Tools</label>
        <div className="grid grid-cols-2 gap-4">
          {availableTools.map(tool => (
            <label key={tool.id} className="flex items-start space-x-3">
              <input
                type="checkbox"
                checked={selectedTools.includes(tool.id)}
                onChange={() => toggleTool(tool.id)}
                className="mt-1"
              />
              <div>
                <div className="font-medium">{tool.name}</div>
                <div className="text-sm text-gray-600">{tool.description}</div>
              </div>
            </label>
          ))}
        </div>
      </div>
      
      <div>
        <label className="block text-sm font-medium">Policy</label>
        <select
          value={policy}
          onChange={(e) => setPolicy(e.target.value)}
          className="mt-1 block w-full rounded-md border-gray-300"
        >
          <option value="react">ReAct (Thought-Action-Observation)</option>
          <option value="plan_execute">Plan-Execute</option>
          <option value="reflection">Reflection</option>
        </select>
      </div>
      
      <div className="grid grid-cols-2 gap-4">
        <div>
          <label className="block text-sm font-medium">Max Steps</label>
          <input
            type="number"
            name="max_steps"
            defaultValue={50}
            min={1}
            max={100}
            className="mt-1 block w-full rounded-md border-gray-300"
          />
        </div>
        <div>
          <label className="block text-sm font-medium">Max Cost ($)</label>
          <input
            type="number"
            name="max_cost"
            defaultValue={10.0}
            step={0.1}
            min={0}
            className="mt-1 block w-full rounded-md border-gray-300"
          />
        </div>
      </div>
      
      <button
        type="submit"
        className="w-full bg-primary-600 text-white py-2 rounded-lg hover:bg-primary-700"
      >
        Create Agent
      </button>
    </form>
  );
}
```

**7. Tests**

```python
# tests/unit/test_agent.py
@pytest.mark.asyncio
async def test_agent_execution():
    # Mock provider
    provider = Mock()
    provider.chat = AsyncMock(return_value=ChatResponse(
        content="I'll search for the bug",
        tool_calls=[{
            "id": "call_1",
            "function": {
                "name": "search_dir",
                "arguments": {"pattern": "*.py"}
            }
        }]
    ))
    
    # Mock tools
    search_tool = Mock()
    search_tool.execute = AsyncMock(return_value="Found: main.py")
    
    # Create agent
    agent = Agent(
        model_provider=provider,
        system_prompt="You are a debugger",
        tools=[search_tool],
        policy=ReActPolicy(),
        max_steps=10
    )
    
    # Run
    result = await agent.run(task={"problem_statement": "Find bug"}, container=None)
    
    assert len(result["steps"]) > 0
    assert result["total_cost"] >= 0
```

**Entregáveis:**
- [ ] Agent configuration schemas
- [ ] Tool system (base + custom tools)
- [ ] SWE-agent integration
- [ ] Policy implementations (ReAct, Plan-Execute)
- [ ] Agent Factory service
- [ ] Frontend Agent Builder
- [ ] Unit tests
- [ ] Integration tests

---

## Prompt 4: Benchmark Runner Implementation

**Contexto:** Você está implementando o Benchmark Runner, o orquestrador que executa benchmarks em Docker containers isolados.

**Objetivo:** Criar sistema completo de execução de benchmarks com paralelização, Docker management, e integração com SWE-bench.

**Requisitos:**

1. **Job Queue (Celery)**
   - Receber runs via API
   - Enfileirar tasks
   - Distribuir entre workers
   - Track progress

2. **Docker Management**
   - Criar containers por task
   - Executar agent no container
   - Coletar logs e patches
   - Cleanup após execução

3. **SWE-bench Integration**
   - Load dataset (lite, verified, full)
   - Use official Docker images
   - Run evaluation harness
   - Parse test results

4. **Real-time Updates**
   - WebSocket para progress
   - Update database
   - Publish to Redis pub/sub

**Implementação:**

**1. Celery Setup**

```python
# app/worker/celery_app.py
from celery import Celery
from app.config import settings

celery = Celery(
    'agent_benchmark',
    broker=settings.CELERY_BROKER_URL,
    backend=settings.CELERY_RESULT_BACKEND
)

celery.conf.update(
    task_serializer='json',
    accept_content=['json'],
    result_serializer='json',
    timezone='UTC',
    enable_utc=True,
    task_track_started=True,
    task_time_limit=3600,  # 1 hour max
    worker_prefetch_multiplier=1,  # One task at a time
)
```

**2. Worker Tasks**

```python
# app/worker/tasks.py
from celery import Task
from app.worker.celery_app import celery
from app.core.runner.docker_manager import DockerManager
from app.core.agents.factory import AgentFactory
import asyncio

class CallbackTask(Task):
    """Base task with callbacks"""
    
    def on_success(self, retval, task_id, args, kwargs):
        # Update run status
        asyncio.run(self._update_status(args[0], 'completed'))
    
    def on_failure(self, exc, task_id, args, kwargs, einfo):
        # Update run status
        asyncio.run(self._update_status(args[0], 'failed', str(exc)))

@celery.task(bind=True, base=CallbackTask, max_retries=3)
def execute_task(self, run_id: str, task_id: str, agent_config: dict):
    """Execute single task"""
    try:
        # Load task from SWE-bench
        task = load_swebench_task(task_id)
        
        # Create Docker container
        docker_mgr = DockerManager()
        container = docker_mgr.create_container(
            image=get_image_for_task(task_id),
            task_id=task_id
        )
        
        # Setup repository
        docker_mgr.setup_repo(container, task)
        
        # Create agent
        agent = AgentFactory.create(agent_config)
        
        # Run agent
        result = asyncio.run(agent.run(task, container))
        
        # Apply patch
        docker_mgr.apply_patch(container, result["patch"])
        
        # Run tests
        test_result = docker_mgr.run_tests(container, task)
        
        # Determine status
        status = "success" if test_result["failed"] == 0 else "failure"
        
        # Save result
        asyncio.run(save_execution_result(
            run_id=run_id,
            task_id=task_id,
            status=status,
            patch=result["patch"],
            steps=result["steps"],
            test_results=test_result,
            cost=result["total_cost"],
            duration=result["duration"]
        ))
        
        # Publish progress
        asyncio.run(publish_progress(run_id))
        
        return {"status": status, "task_id": task_id}
        
    except Exception as e:
        # Retry with exponential backoff
        raise self.retry(exc=e, countdown=60 * (2 ** self.request.retries))
    
    finally:
        # Always cleanup
        if container:
            docker_mgr.destroy_container(container)

@celery.task
def start_run(run_id: str, agent_config: dict, task_ids: list):
    """Start benchmark run"""
    # Dispatch all tasks
    for task_id in task_ids:
        execute_task.delay(run_id, task_id, agent_config)
```

**3. Docker Manager**

```python
# app/core/runner/docker_manager.py
import docker
from typing import Dict, Any

class DockerManager:
    def __init__(self):
        self.client = docker.from_env()
    
    def create_container(self, image: str, task_id: str):
        """Create isolated container"""
        container = self.client.containers.run(
            image=image,
            name=f"swebench-{task_id}",
            detach=True,
            mem_limit="4g",
            cpu_quota=200000,  # 2 CPUs
            network_mode="none",  # No internet
            auto_remove=False,  # Manual cleanup
            environment={
                "TASK_ID": task_id
            }
        )
        return container
    
    def setup_repo(self, container, task: Dict[str, Any]):
        """Clone repo and checkout base commit"""
        commands = [
            f"git clone {task['repo_url']} /workspace",
            f"cd /workspace && git checkout {task['base_commit']}"
        ]
        
        for cmd in commands:
            exit_code, output = container.exec_run(cmd)
            if exit_code != 0:
                raise RuntimeError(f"Setup failed: {output.decode()}")
    
    def apply_patch(self, container, patch: str):
        """Apply generated patch"""
        # Write patch to file
        container.exec_run(f"echo '{patch}' > /tmp/patch.diff")
        
        # Apply patch
        exit_code, output = container.exec_run(
            "cd /workspace && git apply /tmp/patch.diff"
        )
        
        if exit_code != 0:
            raise RuntimeError(f"Patch failed: {output.decode()}")
    
    def run_tests(self, container, task: Dict[str, Any]) -> Dict[str, int]:
        """Run test suite"""
        test_cmd = task.get("test_command", "pytest")
        
        exit_code, output = container.exec_run(
            f"cd /workspace && {test_cmd}",
            environment={"PYTHONPATH": "/workspace"}
        )
        
        # Parse pytest output
        return self._parse_pytest_output(output.decode())
    
    def _parse_pytest_output(self, output: str) -> Dict[str, int]:
        """Parse pytest results"""
        import re
        
        # Look for: "10 passed, 2 failed"
        match = re.search(r'(\d+) passed.*?(\d+) failed', output)
        if match:
            return {
                "passed": int(match.group(1)),
                "failed": int(match.group(2)),
                "errors": 0
            }
        
        # Fallback
        return {"passed": 0, "failed": 1, "errors": 0}
    
    def destroy_container(self, container):
        """Cleanup container"""
        try:
            container.stop(timeout=10)
            container.remove()
        except Exception as e:
            print(f"Cleanup error: {e}")
```

**4. SWE-bench Integration**

```python
# app/core/runner/swebench/dataset.py
import requests
from typing import List, Dict, Any

SWEBENCH_URLS = {
    "lite": "https://swebench.com/data/lite.json",
    "verified": "https://swebench.com/data/verified.json",
    "full": "https://swebench.com/data/full.json"
}

def load_dataset(version: str = "lite") -> List[Dict[str, Any]]:
    """Load SWE-bench dataset"""
    url = SWEBENCH_URLS[version]
    response = requests.get(url)
    response.raise_for_status()
    return response.json()

def get_image_for_task(task_id: str) -> str:
    """Get Docker image for task"""
    # Extract repo from task_id (e.g., "django__django-11001")
    repo = task_id.split("__")[0]
    
    IMAGE_MAP = {
        "django": "swe-bench/sweb.eval.x86_64.django",
        "scikit-learn": "swe-bench/sweb.eval.x86_64.scikit-learn",
        "flask": "swe-bench/sweb.eval.x86_64.flask",
    }
    
    return IMAGE_MAP.get(repo, "swe-bench/sweb.eval:x86_64.latest")
```

**5. WebSocket Progress Updates**

```python
# app/api/websocket.py
from fastapi import WebSocket, WebSocketDisconnect
from app.db.session import AsyncSessionLocal
import asyncio
import redis.asyncio as aioredis

@app.websocket("/ws/runs/{run_id}")
async def run_progress(websocket: WebSocket, run_id: str):
    await websocket.accept()
    
    # Connect to Redis pub/sub
    redis = await aioredis.from_url(settings.REDIS_URL)
    pubsub = redis.pubsub()
    await pubsub.subscribe(f"run:{run_id}:progress")
    
    try:
        async for message in pubsub.listen():
            if message["type"] == "message":
                await websocket.send_json(message["data"])
    except WebSocketDisconnect:
        await pubsub.unsubscribe(f"run:{run_id}:progress")
    finally:
        await redis.close()
```

**6. Frontend - Run Progress**

```tsx
// src/islands/RunProgress.tsx
import { useEffect, useState } from 'react';

export default function RunProgress({ runId }: { runId: string }) {
  const [progress, setProgress] = useState(null);
  const [connected, setConnected] = useState(false);
  
  useEffect(() => {
    const ws = new WebSocket(`ws://localhost:8000/ws/runs/${runId}`);
    
    ws.onopen = () => setConnected(true);
    
    ws.onmessage = (event) => {
      const data = JSON.parse(event.data);
      setProgress(data);
    };
    
    ws.onerror = () => setConnected(false);
    
    return () => ws.close();
  }, [runId]);
  
  if (!connected) {
    return <div>Connecting...</div>;
  }
  
  if (!progress) {
    return <div>Waiting for updates...</div>;
  }
  
  const percentage = (progress.completed / progress.total) * 100;
  
  return (
    <div className="space-y-4">
      <div className="flex justify-between text-sm">
        <span>Progress: {progress.completed}/{progress.total}</span>
        <span>Pass Rate: {(progress.pass_rate * 100).toFixed(1)}%</span>
      </div>
      
      <div className="w-full bg-gray-200 rounded-full h-2">
        <div
          className="bg-primary-600 h-2 rounded-full transition-all"
          style={{ width: `${percentage}%` }}
        />
      </div>
      
      <div className="grid grid-cols-3 gap-4 text-center">
        <div>
          <div className="text-2xl font-bold text-green-600">
            {progress.passed}
          </div>
          <div className="text-sm text-gray-600">Passed</div>
        </div>
        <div>
          <div className="text-2xl font-bold text-red-600">
            {progress.failed}
          </div>
          <div className="text-sm text-gray-600">Failed</div>
        </div>
        <div>
          <div className="text-2xl font-bold text-gray-900">
            ${progress.cost.toFixed(2)}
          </div>
          <div className="text-sm text-gray-600">Cost</div>
        </div>
      </div>
    </div>
  );
}
```

**Entregáveis:**
- [ ] Celery setup and tasks
- [ ] Docker manager
- [ ] SWE-bench integration
- [ ] WebSocket progress updates
- [ ] Frontend progress component
- [ ] Error handling and retries
- [ ] Tests

---

## Prompt 5: Dashboard Implementation

[Continua com 5000+ caracteres...]

## Prompt 6: Testing & CI/CD Implementation

[Continua com 5000+ caracteres...]
