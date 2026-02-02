# Frontend Project Structure

## Estrutura Completa

```
frontend/
├── src/
│   ├── pages/                          # Rotas Astro (SSG)
│   │   ├── index.astro                # Home/Dashboard
│   │   ├── models.astro               # Lista de modelos
│   │   ├── agents.astro               # Lista de agents
│   │   ├── runs.astro                 # Lista de runs
│   │   ├── runs/
│   │   │   ├── [id].astro             # Detalhes do run
│   │   │   └── [id]/[taskId].astro    # Trace de execução
│   │   └── leaderboard.astro          # Leaderboard
│   │
│   ├── layouts/                        # Layouts
│   │   ├── Layout.astro               # Base layout
│   │   └── DashboardLayout.astro      # Dashboard layout
│   │
│   ├── components/                     # Componentes Astro (estáticos)
│   │   ├── Header.astro
│   │   ├── Sidebar.astro
│   │   ├── Footer.astro
│   │   ├── Card.astro
│   │   ├── Table.astro
│   │   └── Badge.astro
│   │
│   ├── islands/                        # Componentes React (interativos)
│   │   ├── models/
│   │   │   ├── ModelRegistry.tsx
│   │   │   └── ModelForm.tsx
│   │   ├── agents/
│   │   │   ├── AgentRegistry.tsx
│   │   │   └── AgentBuilder.tsx
│   │   ├── runs/
│   │   │   ├── RunsOverview.tsx
│   │   │   └── TraceViewer.tsx
│   │   └── settings/
│   │       └── ThemeSettings.tsx
│   │
│   ├── lib/                            # Utilities
│   │   ├── api.ts                     # API client
│   │   ├── cache.ts                   # Cache utilities
│   │   ├── utils.ts                   # General utilities
│   │   ├── useWebSocket.ts            # WebSocket hook
│   │   └── constants.ts               # Constants
│   │
│   ├── types/                          # TypeScript types
│   │   ├── api.ts                     # API types
│   │   └── common.ts                  # Common types
│   │
│   └── styles/
│       └── global.css                 # Tailwind imports + global styles
│
├── src-tauri/                          # Tauri (Desktop)
│   ├── src/
│   │   ├── main.rs                    # Rust entry point
│   │   ├── api.rs                     # API proxy
│   │   └── storage.rs                 # Local storage
│   │
│   ├── icons/                          # App icons
│   ├── Cargo.toml                      # Rust dependencies
│   └── tauri.conf.json                 # Tauri config
│
├── public/                             # Assets estáticos
│   ├── favicon.svg
│   └── robots.txt
│
├── tests/                              # Tests
│   ├── unit/
│   ├── integration/
│   └── e2e/
│
├── .vscode/                            # VSCode config
│   └── settings.json
│
├── astro.config.mjs                    # Astro config
├── tailwind.config.mjs                 # Tailwind config
├── tsconfig.json                       # TypeScript config
├── package.json
└── README.md
```

## Arquivos de Configuração

### `astro.config.mjs`

```javascript
import { defineConfig } from 'astro/config';
import react from '@astrojs/react';
import tailwind from '@astrojs/tailwind';

export default defineConfig({
  integrations: [
    react(),
    tailwind()
  ],
  output: 'static', // SSG
  build: {
    assets: '_assets'
  },
  vite: {
    ssr: {
      noExternal: ['recharts']
    }
  }
});
```

### `tailwind.config.mjs`

```javascript
export default {
  content: ['./src/**/*.{astro,html,js,jsx,ts,tsx}'],
  theme: {
    extend: {
      colors: {
        primary: {
          50: '#eff6ff',
          500: '#3b82f6',
          600: '#2563eb',
          700: '#1d4ed8',
        },
        success: '#10b981',
        warning: '#f59e0b',
        error: '#ef4444',
      },
      fontFamily: {
        sans: ['Inter', 'system-ui', 'sans-serif'],
        mono: ['Fira Code', 'monospace'],
      }
    }
  },
  plugins: []
}
```

### `tsconfig.json`

```json
{
  "extends": "astro/tsconfigs/strict",
  "compilerOptions": {
    "jsx": "react-jsx",
    "jsxImportSource": "react",
    "baseUrl": ".",
    "paths": {
      "@/*": ["./src/*"],
      "@/components/*": ["./src/components/*"],
      "@/islands/*": ["./src/islands/*"],
      "@/lib/*": ["./src/lib/*"],
      "@/types/*": ["./src/types/*"]
    }
  }
}
```

### `package.json`

```json
{
  "name": "agent-benchmark-frontend",
  "type": "module",
  "version": "0.1.0",
  "scripts": {
    "dev": "astro dev",
    "build": "astro build",
    "preview": "astro preview",
    "tauri": "tauri",
    "tauri:dev": "tauri dev",
    "tauri:build": "tauri build",
    "test": "vitest",
    "test:e2e": "playwright test"
  },
  "dependencies": {
    "astro": "^4.0.0",
    "react": "^18.2.0",
    "react-dom": "^18.2.0",
    "@astrojs/react": "^3.0.0",
    "@astrojs/tailwind": "^5.0.0",
    "tailwindcss": "^3.4.0",
    "recharts": "^2.10.0",
    "@tauri-apps/api": "^1.5.0",
    "clsx": "^2.1.0",
    "date-fns": "^3.0.0"
  },
  "devDependencies": {
    "@tauri-apps/cli": "^1.5.0",
    "@types/react": "^18.2.0",
    "@types/react-dom": "^18.2.0",
    "typescript": "^5.3.0",
    "vitest": "^1.0.0",
    "@playwright/test": "^1.40.0"
  }
}
```

### `src-tauri/tauri.conf.json`

```json
{
  "build": {
    "beforeDevCommand": "npm run dev",
    "beforeBuildCommand": "npm run build",
    "devPath": "http://localhost:4321",
    "distDir": "../dist"
  },
  "package": {
    "productName": "Agent Benchmark",
    "version": "0.1.0"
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
        "writeFile": true,
        "scope": ["$APPDATA/*"]
      },
      "dialog": {
        "open": true,
        "save": true
      }
    },
    "bundle": {
      "active": true,
      "identifier": "com.agentbench.app",
      "icon": [
        "icons/32x32.png",
        "icons/128x128.png",
        "icons/icon.icns",
        "icons/icon.ico"
      ]
    },
    "security": {
      "csp": null
    },
    "windows": [
      {
        "title": "Agent Benchmark",
        "width": 1280,
        "height": 800,
        "resizable": true,
        "fullscreen": false
      }
    ]
  }
}
```

## Comandos de Desenvolvimento

```bash
# Instalar dependências
npm install

# Dev (web)
npm run dev

# Dev (desktop)
npm run tauri:dev

# Build (web)
npm run build

# Build (desktop)
npm run tauri:build

# Preview build
npm run preview

# Tests
npm test
npm run test:e2e
```

## Environment Variables

```bash
# .env
PUBLIC_API_URL=http://localhost:8000
PUBLIC_WS_URL=ws://localhost:8000
```

## Estrutura de Componentes

### Layout Base

```astro
---
// src/layouts/Layout.astro
interface Props {
  title: string;
}

const { title } = Astro.props;
---

<!DOCTYPE html>
<html lang="en">
  <head>
    <meta charset="UTF-8" />
    <meta name="viewport" content="width=device-width" />
    <link rel="icon" type="image/svg+xml" href="/favicon.svg" />
    <title>{title} - Agent Benchmark</title>
  </head>
  <body class="bg-gray-50">
    <slot />
  </body>
</html>
```

### Dashboard Layout

```astro
---
// src/layouts/DashboardLayout.astro
import Layout from './Layout.astro';
import Header from '../components/Header.astro';
import Sidebar from '../components/Sidebar.astro';

interface Props {
  title: string;
}

const { title } = Astro.props;
---

<Layout title={title}>
  <div class="flex h-screen">
    <Sidebar />
    <div class="flex-1 flex flex-col">
      <Header />
      <main class="flex-1 overflow-auto p-6">
        <slot />
      </main>
    </div>
  </div>
</Layout>
```

## Melhorias Futuras

1. **Storybook**: Para documentar componentes
2. **Chromatic**: Para visual regression testing
3. **Sentry**: Para error tracking
4. **Analytics**: Plausible ou similar
