# Frontend Stack & Architecture

## Decisão: Astro + Tauri (Excelente escolha!)

### Por que Astro?

✅ **Performance**: Zero JS por padrão, apenas HTML/CSS
✅ **Perfeito para dashboards**: Conteúdo majoritariamente estático
✅ **Islands Architecture**: JS apenas onde necessário (gráficos, real-time)
✅ **Framework agnostic**: Pode usar React/Vue/Svelte em islands
✅ **Build otimizado**: Gera HTML estático, carrega rápido

**Astro é IDEAL para este projeto porque:**
- Leaderboard = tabela estática (renderiza no servidor)
- Gráficos = island interativa (Recharts)
- Forms = island interativa (criar agent/model)
- Real-time updates = island com WebSocket

### Por que Tauri?

✅ **Desktop + Web**: Um código, duas plataformas
✅ **Leve**: Usa WebView nativo (não Electron)
✅ **Seguro**: Rust backend, permissões granulares
✅ **Performance**: Menor footprint que Electron

**Comparação:**
| Feature | Tauri | Electron |
|---------|-------|----------|
| Bundle size | ~3MB | ~120MB |
| RAM usage | ~50MB | ~200MB |
| Backend | Rust | Node.js |
| Startup | Rápido | Lento |

### Stack Completa

```
┌─────────────────────────────────────────────────────────┐
│                    Tauri (Desktop)                      │
│  • Rust backend                                         │
│  • WebView nativo                                       │
│  • Sistema de permissões                               │
└─────────────────────────────────────────────────────────┘
                        │
                        ▼
┌─────────────────────────────────────────────────────────┐
│                  Astro (Frontend)                       │
│  • Static Site Generation (SSG)                         │
│  • Islands Architecture                                 │
│  • TailwindCSS                                          │
└─────────────────────────────────────────────────────────┘
        │                           │
        ▼                           ▼
┌──────────────┐         ┌──────────────────┐
│ Static Pages │         │ Interactive      │
│ • Leaderboard│         │ Islands          │
│ • Run details│         │ • Charts (React) │
│ • Traces     │         │ • Forms (React)  │
└──────────────┘         │ • WebSocket      │
                         └──────────────────┘
```

## Arquitetura Frontend

### 1. Astro Pages (SSG)

**Páginas estáticas geradas no build:**

```
src/pages/
├── index.astro              # Home/Dashboard
├── models.astro             # Lista de modelos
├── agents.astro             # Lista de agents
├── runs.astro               # Lista de runs
├── runs/
│   ├── [id].astro           # Detalhes do run
│   └── [id]/[taskId].astro  # Trace de execução
└── leaderboard.astro        # Leaderboard
```

**Exemplo de página Astro:**

```astro
---
// src/pages/leaderboard.astro
import Layout from '../layouts/Layout.astro';
import LeaderboardTable from '../islands/LeaderboardTable.tsx';

// Fetch data no build (ou server-side se SSR)
const response = await fetch('http://localhost:8000/api/leaderboard');
const data = await response.json();
---

<Layout title="Leaderboard">
  <h1 class="text-3xl font-bold">Leaderboard</h1>
  
  <!-- Tabela estática (HTML puro) -->
  <table class="w-full">
    {data.leaderboard.map(agent => (
      <tr>
        <td>{agent.agent_name}</td>
        <td>{agent.pass_rate}</td>
      </tr>
    ))}
  </table>
  
  <!-- Island interativa (se precisar filtros) -->
  <LeaderboardTable client:load data={data} />
</Layout>
```

### 2. Islands (Componentes Interativos)

**Islands são componentes React/Vue/Svelte que rodam no cliente:**

```tsx
// src/islands/RunProgress.tsx
import { useEffect, useState } from 'react';

export default function RunProgress({ runId }) {
  const [progress, setProgress] = useState(null);
  
  useEffect(() => {
    const ws = new WebSocket(`ws://localhost:8000/ws/runs/${runId}`);
    ws.onmessage = (event) => {
      setProgress(JSON.parse(event.data));
    };
    return () => ws.close();
  }, [runId]);
  
  return (
    <div className="bg-white p-4 rounded-lg shadow">
      <div className="flex justify-between">
        <span>Progress</span>
        <span>{progress?.completed}/{progress?.total}</span>
      </div>
      <div className="w-full bg-gray-200 rounded-full h-2">
        <div 
          className="bg-blue-600 h-2 rounded-full"
          style={{ width: `${(progress?.completed / progress?.total) * 100}%` }}
        />
      </div>
    </div>
  );
}
```

**Uso no Astro:**

```astro
---
import RunProgress from '../islands/RunProgress.tsx';
---

<!-- client:load = carrega imediatamente -->
<RunProgress client:load runId={runId} />

<!-- client:visible = carrega quando visível -->
<Chart client:visible data={chartData} />

<!-- client:idle = carrega quando browser idle -->
<Comments client:idle />
```

### 3. TailwindCSS

**Configuração:**

```js
// tailwind.config.mjs
export default {
  content: ['./src/**/*.{astro,html,js,jsx,ts,tsx}'],
  theme: {
    extend: {
      colors: {
        primary: '#3b82f6',
        secondary: '#8b5cf6',
      }
    }
  },
  plugins: []
}
```

**Uso:**

```astro
<div class="container mx-auto px-4">
  <h1 class="text-3xl font-bold text-gray-900 mb-4">
    Agent Benchmark
  </h1>
  <button class="bg-primary text-white px-4 py-2 rounded-lg hover:bg-blue-600">
    Create Run
  </button>
</div>
```

## Tauri Integration

### 1. Estrutura de Projeto

```
frontend/
├── src/                    # Astro app
├── src-tauri/             # Tauri (Rust)
│   ├── src/
│   │   └── main.rs       # Rust backend
│   ├── Cargo.toml
│   └── tauri.conf.json   # Tauri config
└── package.json
```

### 2. Tauri Config

```json
// src-tauri/tauri.conf.json
{
  "build": {
    "beforeDevCommand": "npm run dev",
    "beforeBuildCommand": "npm run build",
    "devPath": "http://localhost:4321",
    "distDir": "../dist"
  },
  "tauri": {
    "allowlist": {
      "all": false,
      "http": {
        "all": true,
        "request": true,
        "scope": ["http://localhost:8000/**"]
      },
      "fs": {
        "readFile": true,
        "scope": ["$APPDATA/*"]
      }
    },
    "windows": [
      {
        "title": "Agent Benchmark",
        "width": 1280,
        "height": 800
      }
    ]
  }
}
```

### 3. Rust Backend (Tauri Commands)

```rust
// src-tauri/src/main.rs
#[tauri::command]
async fn get_leaderboard() -> Result<String, String> {
    let client = reqwest::Client::new();
    let res = client
        .get("http://localhost:8000/api/leaderboard")
        .send()
        .await
        .map_err(|e| e.to_string())?;
    
    res.text().await.map_err(|e| e.to_string())
}

fn main() {
    tauri::Builder::default()
        .invoke_handler(tauri::generate_handler![get_leaderboard])
        .run(tauri::generate_context!())
        .expect("error while running tauri application");
}
```

### 4. Chamar Rust do Frontend

```tsx
// src/islands/Leaderboard.tsx
import { invoke } from '@tauri-apps/api/tauri';

export default function Leaderboard() {
  const [data, setData] = useState(null);
  
  useEffect(() => {
    // Se for Tauri, usa Rust backend
    if (window.__TAURI__) {
      invoke('get_leaderboard').then(setData);
    } else {
      // Se for web, usa fetch direto
      fetch('/api/leaderboard').then(r => r.json()).then(setData);
    }
  }, []);
  
  return <div>{/* render data */}</div>;
}
```

## Renderização: SSG vs SSR

### SSG (Static Site Generation) - Recomendado

**Quando usar:**
- Leaderboard (atualiza a cada build)
- Lista de runs (histórico)
- Documentação

**Vantagens:**
- ✅ Ultra rápido (HTML puro)
- ✅ Pode hospedar em CDN
- ✅ Zero custo de servidor

**Como:**
```bash
npm run build  # Gera HTML estático em dist/
```

### SSR (Server-Side Rendering) - Opcional

**Quando usar:**
- Dados que mudam frequentemente
- Conteúdo personalizado por usuário

**Como habilitar:**
```js
// astro.config.mjs
export default defineConfig({
  output: 'server',  // ou 'hybrid'
  adapter: node()
});
```

**Recomendação para este projeto:**
- **SSG** para páginas de leitura (leaderboard, runs)
- **Islands** para interatividade (forms, real-time)
- **SSR** apenas se precisar autenticação

## Estrutura de Diretórios

```
frontend/
├── src/
│   ├── pages/              # Rotas (Astro)
│   │   ├── index.astro
│   │   ├── models/
│   │   ├── agents/
│   │   ├── runs/
│   │   └── leaderboard.astro
│   │
│   ├── layouts/            # Layouts
│   │   ├── Layout.astro
│   │   └── DashboardLayout.astro
│   │
│   ├── components/         # Componentes Astro (estáticos)
│   │   ├── Header.astro
│   │   ├── Sidebar.astro
│   │   └── Card.astro
│   │
│   ├── islands/            # Componentes React (interativos)
│   │   ├── ModelForm.tsx
│   │   ├── AgentBuilder.tsx
│   │   ├── RunProgress.tsx
│   │   ├── TraceViewer.tsx
│   │   └── LeaderboardChart.tsx
│   │
│   ├── lib/                # Utilities
│   │   ├── api.ts         # API client
│   │   └── utils.ts
│   │
│   └── styles/
│       └── global.css     # Tailwind imports
│
├── src-tauri/              # Tauri (Desktop)
│   ├── src/
│   │   └── main.rs
│   ├── Cargo.toml
│   └── tauri.conf.json
│
├── public/                 # Assets estáticos
│   └── favicon.svg
│
├── astro.config.mjs
├── tailwind.config.mjs
├── tsconfig.json
└── package.json
```

## Dependencies

```json
{
  "name": "agent-benchmark-frontend",
  "dependencies": {
    "astro": "^4.0.0",
    "react": "^18.2.0",
    "react-dom": "^18.2.0",
    "@astrojs/react": "^3.0.0",
    "@astrojs/tailwind": "^5.0.0",
    "tailwindcss": "^3.4.0",
    "recharts": "^2.10.0",
    "@tauri-apps/api": "^1.5.0"
  },
  "devDependencies": {
    "@tauri-apps/cli": "^1.5.0",
    "typescript": "^5.3.0"
  },
  "scripts": {
    "dev": "astro dev",
    "build": "astro build",
    "tauri": "tauri",
    "tauri:dev": "tauri dev",
    "tauri:build": "tauri build"
  }
}
```

## Comparação: Astro vs Next.js

| Feature | Astro | Next.js |
|---------|-------|---------|
| **Performance** | ⭐⭐⭐⭐⭐ Zero JS | ⭐⭐⭐ React bundle |
| **Simplicidade** | ⭐⭐⭐⭐⭐ Direto | ⭐⭐⭐ Mais complexo |
| **Interatividade** | ⭐⭐⭐ Islands | ⭐⭐⭐⭐⭐ Full React |
| **SEO** | ⭐⭐⭐⭐⭐ HTML puro | ⭐⭐⭐⭐ SSR |
| **Build time** | ⭐⭐⭐⭐ Rápido | ⭐⭐⭐ Mais lento |

**Para este projeto (dashboard de dados):**
- ✅ **Astro** é perfeito: maioria do conteúdo é estático
- ❌ Next.js seria overkill: não precisa de tanto JS

## Melhorias Futuras

1. **PWA**: Service worker para offline
2. **Dark mode**: Tema escuro
3. **i18n**: Internacionalização
4. **Analytics**: Plausible ou similar
