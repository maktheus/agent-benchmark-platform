# Dashboard & UI

## Objetivo

Definir a estrutura e componentes do frontend (Astro + React islands).

## Stack

- **Astro 5.0**: SSG + Islands Architecture
- **React 19**: Interactive components
- **TypeScript**: Type safety
- **TailwindCSS 4.0**: Styling
- **Lucide React**: Icons
- **Vanilla CSS**: Custom design system

## Estrutura de Pastas

```
frontend/
├── src/
│   ├── pages/                     # Routes (Astro)
│   │   ├── index.astro            # Home/Dashboard
│   │   ├── models.astro           # Lista de modelos
│   │   ├── agents.astro           # Lista de agents
│   │   ├── runs.astro             # Lista de runs
│   │   ├── runs/
│   │   │   ├── [id].astro         # Detalhes do run
│   │   │   └── [id]/[taskId].astro # Trace de execução
│   │   └── leaderboard.astro      # Leaderboard
│   ├── islands/                   # React components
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
│   ├── components/               # Astro/Shared components
│   │   ├── Navbar.tsx
│   │   └── dashboard/
│   │       └── StatsCard.tsx
│   └── context/                  # Theme & Language
└── package.json
```

## Páginas Principais

### 1. Home/Dashboard

```
┌─────────────────────────────────────────────────────────┐
│ Agent Benchmark Platform                    [User ▼]   │
├─────────────────────────────────────────────────────────┤
│                                                         │
│ Quick Stats:                                            │
│ ┌──────────┐ ┌──────────┐ ┌──────────┐ ┌──────────┐   │
│ │ 5 Models │ │ 12 Agent │ │ 48 Runs  │ │ 35% Avg  │   │
│ │          │ │          │ │          │ │ Pass Rate│   │
│ └──────────┘ └──────────┘ └──────────┘ └──────────┘   │
│                                                         │
│ Recent Runs:                                            │
│ ┌─────────────────────────────────────────────────────┐ │
│ │ SweAgent-GPT4o-v1 • swe-bench-lite • 25% • Running │ │
│ │ SweAgent-Claude-v2 • swe-bench • 30% • Completed   │ │
│ └─────────────────────────────────────────────────────┘ │
│                                                         │
│ [View Leaderboard] [Create Run]                         │
└─────────────────────────────────────────────────────────┘
```

### 2. Models Page

Ver `01-MODEL-REGISTRY.md` para UI mockups.

### 3. Agent Builder

Ver `02-AGENT-SYSTEM.md` para UI mockups.

### 4. Runs Page

```
┌─────────────────────────────────────────────────────────┐
│ Benchmark Runs                          [+ New Run]    │
├─────────────────────────────────────────────────────────┤
│ Filters: [All Agents ▼] [All Datasets ▼] [All Status ▼]│
│                                                         │
│ ┌─────────────────────────────────────────────────────┐ │
│ │ Run #123 • SweAgent-GPT4o-v1                        │ │
│ │ Dataset: swe-bench-lite • Status: Completed         │ │
│ │ Pass Rate: 35% (105/300) • Cost: $45.50             │ │
│ │ Duration: 2h 15m • Created: 2h ago                  │ │
│ │ [View Details]                                      │ │
│ └─────────────────────────────────────────────────────┘ │
│                                                         │
│ ┌─────────────────────────────────────────────────────┐ │
│ │ Run #122 • SweAgent-Claude-v2                       │ │
│ │ Dataset: swe-bench • Status: Running (150/500)      │ │
│ │ Pass Rate: 28% (42/150) • Cost: $32.10              │ │
│ │ [View Progress] [Cancel]                            │ │
│ └─────────────────────────────────────────────────────┘ │
└─────────────────────────────────────────────────────────┘
```

### 5. Run Details

```
┌─────────────────────────────────────────────────────────┐
│ Run #123 • SweAgent-GPT4o-v1                            │
├─────────────────────────────────────────────────────────┤
│ Dataset: swe-bench-lite • Status: Completed             │
│                                                         │
│ Summary:                                                │
│ • Total Tasks: 300                                      │
│ • Passed: 105 (35%)                                     │
│ • Failed: 180 (60%)                                     │
│ • Errors: 15 (5%)                                       │
│ • Total Cost: $45.50                                    │
│ • Avg Duration: 4.5 min/task                            │
│                                                         │
│ Tasks:                                                  │
│ ┌─────────────────────────────────────────────────────┐ │
│ │ ✓ django__django-11001 • 3.2 min • $0.15           │ │
│ │ ✗ scikit-learn__scikit-learn-10293 • 5.1 min       │ │
│ │ ⚠ flask__flask-4544 • timeout                      │ │
│ └─────────────────────────────────────────────────────┘ │
└─────────────────────────────────────────────────────────┘
```

### 6. Trace Viewer

```
┌─────────────────────────────────────────────────────────┐
│ Task: django__django-11001 • Status: Success            │
├─────────────────────────────────────────────────────────┤
│ Patch:                                                  │
│ ┌─────────────────────────────────────────────────────┐ │
│ │ diff --git a/django/core/management/base.py        │ │
│ │ - old line                                          │ │
│ │ + new line                                          │ │
│ └─────────────────────────────────────────────────────┘ │
│                                                         │
│ Trace (10 steps):                                       │
│ ┌─────────────────────────────────────────────────────┐ │
│ │ 1. Thought: I need to find the bug                  │ │
│ │ 2. Action: search_file "error" main.py              │ │
│ │ 3. Observation: Found in line 42                    │ │
│ │ 4. Action: edit 42:42 < fixed code >                │ │
│ │ 5. Observation: File edited                         │ │
│ │ 6. Action: run_test tests/test_main.py              │ │
│ │ 7. Observation: All tests passed                    │ │
│ │ 8. Action: submit                                   │ │
│ └─────────────────────────────────────────────────────┘ │
│                                                         │
│ Test Results:                                           │
│ • Passed: 10                                            │
│ • Failed: 0                                             │
└─────────────────────────────────────────────────────────┘
```

### 7. Leaderboard

```
┌─────────────────────────────────────────────────────────┐
│ Leaderboard                                             │
├─────────────────────────────────────────────────────────┤
│ Dataset: [swe-bench-lite ▼]                             │
│                                                         │
│ ┌─────────────────────────────────────────────────────┐ │
│ │ Rank │ Agent          │ Model   │ Pass@1 │ Cost    │ │
│ ├──────┼────────────────┼─────────┼────────┼─────────┤ │
│ │ 1    │ SweAgent-v3    │ GPT-4o  │ 35%    │ $45.50  │ │
│ │ 2    │ SweAgent-v2    │ Claude  │ 30%    │ $38.20  │ │
│ │ 3    │ SweAgent-v1    │ Llama3  │ 18%    │ $0.00   │ │
│ └─────────────────────────────────────────────────────┘ │
└─────────────────────────────────────────────────────────┘
```

## Componentes Reutilizáveis

### TraceViewer
- Mostra steps do agent
- Syntax highlighting para código
- Collapsible steps

### DiffViewer
- Mostra git diff com cores
- Side-by-side ou unified view

### ProgressBar
- Real-time progress via WebSocket
- Mostra pass rate atual

### CostEstimator
- Estima custo antes de rodar
- Baseado em histórico

## Melhorias Futuras

1. **Custom benchmarks**: Usuário pode subir seus próprios tasks
2. **A/B testing**: Comparar 2 agents lado-a-lado
3. **Notifications**: Alertas quando run completar
4. **Live debugging**: Attach to container durante execução
