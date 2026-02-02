# Frontend Documentation

## Visão Geral

Esta pasta contém a documentação técnica completa do frontend da plataforma Agent Benchmark.

## Stack Tecnológica

- **Astro 4.0**: Framework principal (SSG + Islands)
- **React 18**: Para componentes interativos (islands)
- **TailwindCSS**: Styling
- **Tauri**: Desktop app (opcional)
- **TypeScript**: Type safety

## Por que Astro?

✅ **Performance**: Zero JS por padrão
✅ **Perfeito para dashboards**: Conteúdo majoritariamente estático
✅ **Islands Architecture**: JS apenas onde necessário
✅ **SEO**: HTML puro gerado no build

## Por que Tauri?

✅ **Desktop + Web**: Um código, duas plataformas
✅ **Leve**: ~3MB vs ~120MB (Electron)
✅ **Seguro**: Rust backend
✅ **Performance**: Menor footprint

## Documentos

### [01-STACK-ARCHITECTURE.md](./01-STACK-ARCHITECTURE.md)
**Stack tecnológica e decisões arquiteturais**

- Por que Astro + Tauri
- Comparação com Next.js
- Islands Architecture
- SSG vs SSR
- Tauri integration
- Dependencies

### [02-COMMUNICATION.md](./02-COMMUNICATION.md)
**Padrões de comunicação Frontend ↔ Backend**

- REST API (Fetch)
- WebSocket (Real-time)
- Tauri integration (Rust proxy)
- Data fetching strategies (SSG, Client-side, Hybrid)
- Error handling
- Caching
- Type safety

### [03-PROJECT-STRUCTURE.md](./03-PROJECT-STRUCTURE.md)
**Estrutura completa de diretórios e arquivos**

- Árvore de diretórios
- Arquivos de configuração (astro.config, tailwind.config, etc.)
- Comandos de desenvolvimento
- Environment variables

## Quick Start

```bash
# 1. Install dependencies
cd frontend
npm install

# 2. Configure environment
cp .env.example .env

# 3. Run dev server (web)
npm run dev

# 4. Run dev server (desktop)
npm run tauri:dev

# 5. Build
npm run build              # Web
npm run tauri:build        # Desktop
```

## Estrutura de Páginas

```
src/pages/
├── index.astro              # Home/Dashboard
├── models/                  # Model management
├── agents/                  # Agent builder
├── runs/                    # Benchmark runs
└── leaderboard.astro        # Leaderboard
```

## Componentes

### Static Components (Astro)
- `Header.astro`
- `Sidebar.astro`
- `Card.astro`

### Interactive Islands (React)
- `ModelForm.tsx`
- `AgentBuilder.tsx`
- `RunProgress.tsx`
- `TraceViewer.tsx`

## Comunicação com Backend

```typescript
// src/lib/api.ts
import { api } from '@/lib/api';

// Fetch data
const models = await api.get('/api/models');

// Create resource
const model = await api.post('/api/models', data);

// Real-time updates
const { data } = useWebSocket(`ws://localhost:8000/ws/runs/${id}`);
```

## Testing

```bash
# Unit tests
npm test

# E2E tests
npm run test:e2e

# Coverage
npm run test:coverage
```

## Contribuindo

Ao adicionar novas features:

1. Atualize a documentação relevante
2. Adicione testes (unit + E2E)
3. Use TypeScript para type safety
4. Siga padrões de código (Prettier, ESLint)
