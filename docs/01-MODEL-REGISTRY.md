# Model Registry

## Objetivo

O **Model Registry** é o catálogo centralizado de todos os modelos disponíveis (SaaS e locais) que podem ser usados para criar agents.

## Responsabilidades

1. **Cadastro**: Adicionar novos modelos (OpenAI, Anthropic, Ollama, vLLM, etc.)
2. **Validação**: Testar conexão e detectar capabilities
3. **Abstração**: Interface única para diferentes providers
4. **Gerenciamento**: CRUD de modelos, atualização de credenciais

## Estrutura de Pastas

```
backend/app/
├── core/providers/
│   ├── __init__.py
│   ├── base.py                    # ModelProvider (abstract base class)
│   ├── openai_provider.py         # OpenAI implementation
│   ├── registry.py                # ProviderRegistry (factory)
├── db/repositories/
│   └── model_repository.py       # Data access for models
```

## Interface Unificada: `ModelProvider`

Todos os providers implementam esta interface:

```python
class ModelProvider(ABC):
    @abstractmethod
    def list_models(self) -> List[str]:
        """Lista modelos disponíveis do provider."""
        
    @abstractmethod
    def capabilities(self, model_name: str) -> ModelCapabilities:
        """Retorna capabilities do modelo."""
        
    @abstractmethod
    def chat(self, 
             messages: List[Message], 
             model: str,
             params: GenerationParams) -> ChatResponse:
        """Gera resposta do modelo."""
        
    @abstractmethod
    def validate_connection(self) -> bool:
        """Testa se o provider está acessível."""
```

## Tipos de Providers

### 1. SaaS Providers (OpenAI, Anthropic, etc.)

**Características:**
- Requerem API key
- Têm rate limits e custos
- Modelos pré-hospedados
- Capabilities fixas por modelo

**Fluxo de Cadastro:**
```
1. User fornece: provider, api_key, model_name
2. Backend valida: chama list_models() para confirmar acesso
3. Backend detecta: capabilities via API metadata
4. Salva no DB: model config + encrypted api_key
```

**Exemplo de Config (OpenAI):**
```json
{
  "provider": "openai",
  "model_name": "gpt-4o",
  "api_key_env": "OPENAI_API_KEY",
  "base_url": null,
  "capabilities": {
    "function_calling": true,
    "vision": true,
    "context_window": 128000,
    "max_output_tokens": 16384,
    "supports_seed": true
  }
}
```

### 2. Local Providers (Ollama, vLLM, llama.cpp)

**Características:**
- Requerem URL do servidor local
- Sem custos por request
- Modelos baixados/hospedados pelo usuário
- Capabilities podem variar

**Fluxo de Cadastro:**
```
1. User fornece: provider, base_url
2. Backend lista: modelos disponíveis via API (ex: GET /api/tags)
3. User seleciona: modelo da lista
4. Backend detecta: capabilities (pode ser manual ou via API)
5. Salva no DB: model config
```

**Exemplo de Config (Ollama):**
```json
{
  "provider": "ollama",
  "model_name": "llama3:70b",
  "api_key_env": null,
  "base_url": "http://localhost:11434",
  "capabilities": {
    "function_calling": false,
    "vision": false,
    "context_window": 8192,
    "max_output_tokens": 4096,
    "supports_seed": true
  }
}
```

## Mapeamento de Parâmetros

Cada provider tem seu próprio formato de API. O `ModelProvider` traduz parâmetros genéricos para o formato específico.

### Parâmetros Genéricos (`GenerationParams`)

```python
@dataclass
class GenerationParams:
    temperature: float = 0.7
    top_p: float = 1.0
    max_tokens: int = 4096
    stop: List[str] = None
    seed: int = None
    frequency_penalty: float = 0.0
    presence_penalty: float = 0.0
```

### Mapeamento por Provider

| Parâmetro Genérico | OpenAI | Ollama | Anthropic |
|--------------------|--------|--------|-----------|
| `temperature` | `temperature` | `options.temperature` | `temperature` |
| `top_p` | `top_p` | `options.top_p` | `top_p` |
| `max_tokens` | `max_tokens` | `options.num_predict` | `max_tokens` |
| `seed` | `seed` | `options.seed` | ❌ (não suporta) |
| `stop` | `stop` | `options.stop` | `stop_sequences` |

**Exemplo de tradução (Ollama):**
```python
def chat(self, messages, model, params):
    ollama_request = {
        "model": model,
        "messages": messages,
        "options": {
            "temperature": params.temperature,
            "top_p": params.top_p,
            "num_predict": params.max_tokens,
            "seed": params.seed,
            "stop": params.stop
        }
    }
    response = requests.post(f"{self.base_url}/api/chat", json=ollama_request)
    return self._parse_response(response)
```

## Capabilities Detection

Cada modelo tem capabilities diferentes. O registry detecta automaticamente quando possível.

### Capabilities Importantes

```python
@dataclass
class ModelCapabilities:
    function_calling: bool       # Suporta tool calling?
    vision: bool                 # Suporta imagens?
    context_window: int          # Tamanho máximo de contexto
    max_output_tokens: int       # Máximo de tokens de saída
    supports_seed: bool          # Suporta seed para reprodutibilidade?
    supports_streaming: bool     # Suporta streaming?
```

### Como Detectar

**OpenAI:**
- Usar API `/v1/models/{model}` para obter metadata
- Hardcode para modelos conhecidos (gpt-4o, o1, etc.)

**Ollama:**
- Chamar `GET /api/show` para obter modelfile
- Parsear parâmetros suportados

**vLLM:**
- Geralmente compatível com OpenAI API
- Capabilities dependem do modelo carregado

## Database Schema

```sql
CREATE TABLE models (
    id UUID PRIMARY KEY,
    name VARCHAR(255) NOT NULL,
    provider VARCHAR(50) NOT NULL,  -- 'openai', 'ollama', etc.
    model_name VARCHAR(255) NOT NULL,
    base_url VARCHAR(512),
    api_key_encrypted TEXT,
    capabilities JSONB NOT NULL,
    default_params JSONB,
    created_at TIMESTAMP DEFAULT NOW(),
    updated_at TIMESTAMP DEFAULT NOW(),
    UNIQUE(provider, model_name, base_url)
);
```

## API Endpoints

### `POST /api/models`
Cadastra um novo modelo.

**Request:**
```json
{
  "name": "GPT-4o Production",
  "provider": "openai",
  "model_name": "gpt-4o",
  "api_key": "sk-...",
  "default_params": {
    "temperature": 0.7,
    "max_tokens": 4096
  }
}
```

**Response:**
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
  "status": "validated"
}
```

### `GET /api/models`
Lista todos os modelos cadastrados.

### `GET /api/models/{id}`
Detalhes de um modelo específico.

### `PUT /api/models/{id}`
Atualiza configuração (ex: trocar API key).

### `DELETE /api/models/{id}`
Remove modelo (só se não estiver sendo usado por agents).

### `POST /api/models/test-credentials`
Testa credenciais e lista modelos disponíveis no provider.

## UI Components

### Tela: Model Registry

```
┌─────────────────────────────────────────────────────────┐
│ Models                                    [+ Add Model] │
├─────────────────────────────────────────────────────────┤
│                                                         │
│ ┌─────────────────────────────────────────────────────┐ │
│ │ GPT-4o Production                        [Edit] [×] │ │
│ │ Provider: OpenAI • Model: gpt-4o                    │ │
│ │ ✓ Function Calling  ✓ Vision  Context: 128k        │ │
│ └─────────────────────────────────────────────────────┘ │
│                                                         │
│ ┌─────────────────────────────────────────────────────┐ │
│ │ Llama 3 70B Local                        [Edit] [×] │ │
│ │ Provider: Ollama • Model: llama3:70b                │ │
│ │ ✗ Function Calling  ✗ Vision  Context: 8k          │ │
│ └─────────────────────────────────────────────────────┘ │
│                                                         │
└─────────────────────────────────────────────────────────┘
```

### Modal: Add Model (SaaS)

```
┌─────────────────────────────────────────┐
│ Add Model                               │
├─────────────────────────────────────────┤
│ Provider: [OpenAI ▼]                    │
│ Model Name: [gpt-4o]                    │
│ API Key: [••••••••••]                   │
│                                         │
│ Default Parameters (Optional):          │
│ Temperature: [0.7]                      │
│ Max Tokens: [4096]                      │
│                                         │
│ [Test Connection] [Cancel] [Save]       │
└─────────────────────────────────────────┘
```

### Modal: Add Model (Local)

```
┌─────────────────────────────────────────┐
│ Add Model                               │
├─────────────────────────────────────────┤
│ Provider: [Ollama ▼]                    │
│ Base URL: [http://localhost:11434]     │
│ [Fetch Models]                          │
│                                         │
│ Available Models:                       │
│ ○ llama3:70b                           │
│ ○ codellama:34b                        │
│ ● mistral:7b                           │
│                                         │
│ [Cancel] [Add Selected]                 │
└─────────────────────────────────────────┘
```

## Pontos de Atenção

### 1. Segurança de API Keys
- **Nunca** retornar API keys em responses
- Usar encryption at rest (ex: Fernet, AWS KMS)
- Permitir rotação de keys sem quebrar agents

### 2. Rate Limiting
- Implementar retry com backoff exponencial
- Respeitar headers de rate limit (ex: `X-RateLimit-Remaining`)
- Queue de requests para evitar burst

### 3. Versionamento de Modelos
- Modelos SaaS podem mudar (ex: `gpt-4o` pode ser atualizado)
- Salvar snapshot da versão exata quando possível
- Alertar usuário quando modelo for deprecated

### 4. Fallback e Circuit Breaker
- Se provider estiver offline, marcar como indisponível
- Não tentar usar modelo offline em novos runs
- Retry automático após X minutos

## Melhorias Futuras

1. **Auto-discovery**: Detectar modelos Ollama automaticamente via mDNS
2. **Cost tracking**: Calcular custo estimado antes de rodar
3. **Model comparison**: Comparar capabilities lado-a-lado
4. **Shared models**: Modelos compartilhados entre usuários (multi-tenant)
