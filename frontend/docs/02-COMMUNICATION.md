# Frontend-Backend Communication

## Visão Geral

```
┌──────────────────────────────────────────────────────────┐
│              Tauri Desktop App                           │
│  ┌────────────────────────────────────────────────────┐  │
│  │         Astro Frontend (WebView)                   │  │
│  │  ┌──────────────┐        ┌──────────────┐         │  │
│  │  │ Static Pages │        │   Islands    │         │  │
│  │  │  (HTML/CSS)  │        │   (React)    │         │  │
│  │  └──────────────┘        └──────────────┘         │  │
│  └────────────────────────────────────────────────────┘  │
│              │                      │                     │
│              │                      │                     │
│         ┌────┴──────────────────────┴────┐               │
│         │   Tauri Rust Backend          │               │
│         │   • HTTP proxy                │               │
│         │   • Local storage             │               │
│         └───────────────────────────────┘               │
└──────────────────────────────────────────────────────────┘
                        │
                        ▼ HTTP/WebSocket
┌──────────────────────────────────────────────────────────┐
│              FastAPI Backend                             │
│  • REST API                                              │
│  • WebSocket                                             │
│  • PostgreSQL                                            │
└──────────────────────────────────────────────────────────┘
```

## 1. REST API Communication

### Padrão: Fetch API com Abstração

```typescript
// src/lib/api.ts
const API_BASE_URL = import.meta.env.PUBLIC_API_URL || 'http://localhost:8000';

class ApiClient {
  private baseUrl: string;
  
  constructor(baseUrl: string) {
    this.baseUrl = baseUrl;
  }
  
  async get<T>(endpoint: string): Promise<T> {
    const response = await fetch(`${this.baseUrl}${endpoint}`);
    if (!response.ok) {
      throw new Error(`API error: ${response.statusText}`);
    }
    return response.json();
  }
  
  async post<T>(endpoint: string, data: any): Promise<T> {
    const response = await fetch(`${this.baseUrl}${endpoint}`, {
      method: 'POST',
      headers: { 'Content-Type': 'application/json' },
      body: JSON.stringify(data)
    });
    if (!response.ok) {
      throw new Error(`API error: ${response.statusText}`);
    }
    return response.json();
  }
  
  // ... put, delete, etc.
}

export const api = new ApiClient(API_BASE_URL);
```

### Uso em Astro Pages (SSG)

```astro
---
// src/pages/leaderboard.astro
import { api } from '../lib/api';

// Fetch no build time (SSG)
const leaderboard = await api.get('/api/leaderboard');
---

<Layout title="Leaderboard">
  <table>
    {leaderboard.map(agent => (
      <tr>
        <td>{agent.name}</td>
        <td>{agent.pass_rate}</td>
      </tr>
    ))}
  </table>
</Layout>
```

### Uso em Islands (Client-side)

```tsx
// src/islands/ModelForm.tsx
import { useState } from 'react';
import { api } from '../lib/api';

export default function ModelForm() {
  const [loading, setLoading] = useState(false);
  
  const handleSubmit = async (e) => {
    e.preventDefault();
    setLoading(true);
    
    try {
      const model = await api.post('/api/models', {
        name: 'GPT-4o',
        provider: 'openai',
        api_key: '...'
      });
      
      // Redirect ou atualizar UI
      window.location.href = `/models`;
    } catch (error) {
      alert(error.message);
    } finally {
      setLoading(false);
    }
  };
  
  return (
    <form onSubmit={handleSubmit}>
      {/* form fields */}
      <button disabled={loading}>
        {loading ? 'Creating...' : 'Create Model'}
      </button>
    </form>
  );
}
```

## 2. WebSocket Communication (Real-time)

### Pattern: WebSocket Hook

```typescript
// src/lib/useWebSocket.ts
import { useEffect, useState } from 'react';

export function useWebSocket<T>(url: string) {
  const [data, setData] = useState<T | null>(null);
  const [error, setError] = useState<Error | null>(null);
  const [connected, setConnected] = useState(false);
  
  useEffect(() => {
    const ws = new WebSocket(url);
    
    ws.onopen = () => {
      setConnected(true);
      setError(null);
    };
    
    ws.onmessage = (event) => {
      const parsed = JSON.parse(event.data);
      setData(parsed);
    };
    
    ws.onerror = (event) => {
      setError(new Error('WebSocket error'));
    };
    
    ws.onclose = () => {
      setConnected(false);
    };
    
    return () => {
      ws.close();
    };
  }, [url]);
  
  return { data, error, connected };
}
```

### Uso em Island

```tsx
// src/islands/RunProgress.tsx
import { useWebSocket } from '../lib/useWebSocket';

export default function RunProgress({ runId }) {
  const { data: progress, connected } = useWebSocket(
    `ws://localhost:8000/ws/runs`
  );
  
  if (!connected) {
    return <div>Connecting...</div>;
  }
  
  return (
    <div>
      <div className="flex justify-between">
        <span>Progress</span>
        <span>{progress?.completed}/{progress?.total}</span>
      </div>
      <ProgressBar 
        value={progress?.completed} 
        max={progress?.total} 
      />
      <div className="text-sm text-gray-600">
        Pass Rate: {(progress?.pass_rate * 100).toFixed(1)}%
      </div>
    </div>
  );
}
```

## 3. Tauri Integration (Desktop)

### API Client com Tauri v2 Support

```typescript
// src/lib/api.ts
import { invoke } from '@tauri-apps/api/core';

const isTauri = typeof window !== 'undefined' && window.__TAURI__;

class ApiClient {
  async get<T>(endpoint: string): Promise<T> {
    if (isTauri) {
      const response = await invoke<string>('api_get', { endpoint });
      return JSON.parse(response);
    } else {
      const response = await fetch(`${API_BASE_URL}${endpoint}`);
      return response.json();
    }
  }
  // ...
}
```

### Rust Commands (Tauri v2)

```rust
// src-tauri/src/lib.rs
#[tauri::command]
async fn api_get(endpoint: String) -> Result<String, String> {
    let url = format!("http://localhost:8000{}", endpoint);
    let client = reqwest::Client::new();
    let response = client.get(&url).send().await.map_err(|e| e.to_string())?;
    response.text().await.map_err(|e| e.to_string())
}
```

## 4. Data Fetching Strategies

### Strategy 1: Build-time (SSG)

**Quando usar:**
- Dados que mudam raramente (leaderboard histórico)
- SEO importante

```astro
---
// Fetch no build
const data = await api.get('/api/leaderboard');
---

<div>{/* render data */}</div>
```

**Rebuild:**
```bash
# Rebuild quando dados mudarem
npm run build
```

### Strategy 2: Client-side (Islands)

**Quando usar:**
- Dados que mudam frequentemente
- Interatividade necessária

```tsx
// src/islands/LiveLeaderboard.tsx
export default function LiveLeaderboard() {
  const [data, setData] = useState(null);
  
  useEffect(() => {
    // Fetch inicial
    api.get('/api/leaderboard').then(setData);
    
    // Poll a cada 30s
    const interval = setInterval(() => {
      api.get('/api/leaderboard').then(setData);
    }, 30000);
    
    return () => clearInterval(interval);
  }, []);
  
  return <div>{/* render data */}</div>;
}
```

### Strategy 3: Hybrid (SSG + Client hydration)

**Quando usar:**
- Melhor de ambos os mundos

```astro
---
// Fetch no build (fast initial load)
const initialData = await api.get('/api/leaderboard');
---

<!-- Renderiza dados iniciais (HTML) -->
<div id="leaderboard">
  {initialData.map(agent => <div>{agent.name}</div>)}
</div>

<!-- Hydrate com dados frescos (JS) -->
<LiveLeaderboard client:load initialData={initialData} />
```

## 5. Error Handling

### Global Error Handler

```typescript
// src/lib/api.ts
export class ApiError extends Error {
  constructor(
    public status: number,
    public code: string,
    message: string
  ) {
    super(message);
  }
}

class ApiClient {
  async get<T>(endpoint: string): Promise<T> {
    try {
      const response = await fetch(`${this.baseUrl}${endpoint}`);
      
      if (!response.ok) {
        const error = await response.json();
        throw new ApiError(
          response.status,
          error.error?.code || 'UNKNOWN',
          error.error?.message || 'Unknown error'
        );
      }
      
      return response.json();
    } catch (error) {
      if (error instanceof ApiError) {
        throw error;
      }
      throw new ApiError(0, 'NETWORK_ERROR', 'Network error');
    }
  }
}
```

### Error Boundary (React)

```tsx
// src/islands/ErrorBoundary.tsx
import { Component, ReactNode } from 'react';

export class ErrorBoundary extends Component<
  { children: ReactNode },
  { hasError: boolean; error: Error | null }
> {
  state = { hasError: false, error: null };
  
  static getDerivedStateFromError(error: Error) {
    return { hasError: true, error };
  }
  
  render() {
    if (this.state.hasError) {
      return (
        <div className="bg-red-50 p-4 rounded">
          <h2 className="text-red-800 font-bold">Something went wrong</h2>
          <p className="text-red-600">{this.state.error?.message}</p>
        </div>
      );
    }
    
    return this.props.children;
  }
}
```

## 6. Loading States

### Skeleton Loader

```tsx
// src/components/Skeleton.tsx
export function Skeleton({ className }: { className?: string }) {
  return (
    <div className={`animate-pulse bg-gray-200 rounded ${className}`} />
  );
}

// Uso
<Skeleton className="h-8 w-full mb-2" />
<Skeleton className="h-8 w-3/4" />
```

### Suspense Pattern

```tsx
// src/islands/RunList.tsx
import { Suspense } from 'react';

export default function RunList() {
  return (
    <Suspense fallback={<Skeleton />}>
      <RunListContent />
    </Suspense>
  );
}
```

## 7. Caching Strategy

### Local Storage Cache

```typescript
// src/lib/cache.ts
export class Cache {
  static get<T>(key: string): T | null {
    const item = localStorage.getItem(key);
    if (!item) return null;
    
    const { data, expiry } = JSON.parse(item);
    if (Date.now() > expiry) {
      localStorage.removeItem(key);
      return null;
    }
    
    return data;
  }
  
  static set<T>(key: string, data: T, ttl: number = 300000) {
    const item = {
      data,
      expiry: Date.now() + ttl
    };
    localStorage.setItem(key, JSON.stringify(item));
  }
}

// Uso
const cached = Cache.get('leaderboard');
if (cached) {
  return cached;
}

const fresh = await api.get('/api/leaderboard');
Cache.set('leaderboard', fresh, 60000); // 1 min
```

## 8. Type Safety (TypeScript)

### Shared Types

```typescript
// src/types/api.ts
export interface Model {
  id: string;
  name: string;
  provider: 'openai' | 'anthropic' | 'ollama';
  model_name: string;
  capabilities: {
    function_calling: boolean;
    vision: boolean;
    context_window: number;
  };
}

export interface Agent {
  id: string;
  name: string;
  model_id: string;
  system_prompt: string;
  tools: string[];
}

export interface Run {
  id: string;
  agent_id: string;
  status: 'pending' | 'running' | 'completed' | 'failed';
  progress: {
    completed: number;
    total: number;
    pass_rate: number;
  };
}
```

### Typed API Client

```typescript
// src/lib/api.ts
import type { Model, Agent, Run } from '../types/api';

class ApiClient {
  async getModels(): Promise<Model[]> {
    return this.get<Model[]>('/api/models');
  }
  
  async createAgent(data: Partial<Agent>): Promise<Agent> {
    return this.post<Agent>('/api/agents', data);
  }
  
  async getRun(id: string): Promise<Run> {
    return this.get<Run>(`/api/runs/${id}`);
  }
}
```

## Diagrama de Sequência (Create Run)

```
Frontend         Tauri           FastAPI         Celery
   │               │               │               │
   │──invoke()────>│               │               │
   │               │──POST /runs──>│               │
   │               │               │──enqueue─────>│
   │               │<──201─────────│               │
   │<──response────│               │               │
   │               │               │               │
   │──WS connect──────────────────>│               │
   │               │               │<──publish─────│
   │<──progress────────────────────│               │
```

## Melhorias Futuras

1. **GraphQL**: Para queries complexas
2. **Service Worker**: Offline support
3. **Optimistic Updates**: UI updates antes de API response
4. **Request deduplication**: Evitar requests duplicadas
