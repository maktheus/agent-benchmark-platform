# Design System

## Visão Geral

Design system completo para Agent Benchmark Platform, garantindo consistência visual e experiência de usuário coesa.

---

## 1. Princípios de Design

### Clareza
- Interface deve ser auto-explicativa
- Hierarquia visual clara
- Feedback imediato para ações

### Eficiência
- Minimizar cliques para tarefas comuns
- Atalhos de teclado
- Defaults inteligentes

### Confiabilidade
- Estados de loading claros
- Mensagens de erro úteis
- Confirmação para ações destrutivas

### Profissionalismo
- Visual clean e moderno
- Dados apresentados de forma clara
- Credibilidade técnica

---

## 2. Cores

### Paleta Principal

```css
/* Primary - Blue (Ação, Links) */
--primary-50:  #eff6ff;
--primary-100: #dbeafe;
--primary-200: #bfdbfe;
--primary-300: #93c5fd;
--primary-400: #60a5fa;
--primary-500: #3b82f6;  /* Main */
--primary-600: #2563eb;
--primary-700: #1d4ed8;
--primary-800: #1e40af;
--primary-900: #1e3a8a;

/* Success - Green (Pass, Sucesso) */
--success-50:  #f0fdf4;
--success-500: #10b981;  /* Main */
--success-700: #047857;

/* Warning - Orange (Atenção) */
--warning-50:  #fffbeb;
--warning-500: #f59e0b;  /* Main */
--warning-700: #b45309;

/* Error - Red (Falha, Erro) */
--error-50:  #fef2f2;
--error-500: #ef4444;  /* Main */
--error-700: #b91c1c;

/* Neutral - Gray (Texto, Backgrounds) */
--gray-50:  #f9fafb;
--gray-100: #f3f4f6;
--gray-200: #e5e7eb;
--gray-300: #d1d5db;
--gray-400: #9ca3af;
--gray-500: #6b7280;
--gray-600: #4b5563;
--gray-700: #374151;
--gray-800: #1f2937;
--gray-900: #111827;
```

### Uso de Cores

| Elemento | Cor | Uso |
|----------|-----|-----|
| **Botão primário** | primary-600 | Ações principais |
| **Link** | primary-600 | Links clicáveis |
| **Success badge** | success-500 | Task passou |
| **Error badge** | error-500 | Task falhou |
| **Warning badge** | warning-500 | Timeout, atenção |
| **Background** | gray-50 | Fundo da página |
| **Card** | white | Cards e containers |
| **Texto principal** | gray-900 | Texto principal |
| **Texto secundário** | gray-600 | Texto secundário |
| **Border** | gray-200 | Bordas sutis |

---

## 3. Tipografia

### Fontes

```css
/* Sans-serif (UI) */
--font-sans: 'Inter', system-ui, -apple-system, sans-serif;

/* Monospace (Código, IDs) */
--font-mono: 'Fira Code', 'Consolas', monospace;
```

### Escalas

```css
/* Font Sizes */
--text-xs:   0.75rem;  /* 12px */
--text-sm:   0.875rem; /* 14px */
--text-base: 1rem;     /* 16px */
--text-lg:   1.125rem; /* 18px */
--text-xl:   1.25rem;  /* 20px */
--text-2xl:  1.5rem;   /* 24px */
--text-3xl:  1.875rem; /* 30px */
--text-4xl:  2.25rem;  /* 36px */

/* Font Weights */
--font-normal:   400;
--font-medium:   500;
--font-semibold: 600;
--font-bold:     700;

/* Line Heights */
--leading-tight:  1.25;
--leading-normal: 1.5;
--leading-relaxed: 1.75;
```

### Hierarquia

| Elemento | Size | Weight | Color |
|----------|------|--------|-------|
| **H1** | 2.25rem | 700 | gray-900 |
| **H2** | 1.875rem | 600 | gray-900 |
| **H3** | 1.5rem | 600 | gray-900 |
| **Body** | 1rem | 400 | gray-700 |
| **Small** | 0.875rem | 400 | gray-600 |
| **Code** | 0.875rem | 400 | gray-800 |

---

## 4. Espaçamento

### Escala

```css
--space-1:  0.25rem;  /* 4px */
--space-2:  0.5rem;   /* 8px */
--space-3:  0.75rem;  /* 12px */
--space-4:  1rem;     /* 16px */
--space-5:  1.25rem;  /* 20px */
--space-6:  1.5rem;   /* 24px */
--space-8:  2rem;     /* 32px */
--space-10: 2.5rem;   /* 40px */
--space-12: 3rem;     /* 48px */
--space-16: 4rem;     /* 64px */
```

### Uso

| Contexto | Espaçamento |
|----------|-------------|
| Entre elementos inline | space-2 (8px) |
| Entre parágrafos | space-4 (16px) |
| Entre seções | space-8 (32px) |
| Padding de card | space-6 (24px) |
| Margin de container | space-8 (32px) |

---

## 5. Componentes

### Button

```tsx
// Primary
<button className="
  bg-primary-600 hover:bg-primary-700
  text-white font-medium
  px-4 py-2 rounded-lg
  transition-colors
">
  Create Run
</button>

// Secondary
<button className="
  bg-white hover:bg-gray-50
  text-gray-700 font-medium
  border border-gray-300
  px-4 py-2 rounded-lg
  transition-colors
">
  Cancel
</button>

// Danger
<button className="
  bg-error-600 hover:bg-error-700
  text-white font-medium
  px-4 py-2 rounded-lg
  transition-colors
">
  Delete
</button>
```

### Card

```tsx
<div className="
  bg-white
  border border-gray-200
  rounded-lg
  p-6
  shadow-sm
  hover:shadow-md
  transition-shadow
">
  {/* Content */}
</div>
```

### Badge

```tsx
// Success
<span className="
  inline-flex items-center
  px-2.5 py-0.5
  rounded-full
  text-xs font-medium
  bg-success-100 text-success-800
">
  Passed
</span>

// Error
<span className="
  inline-flex items-center
  px-2.5 py-0.5
  rounded-full
  text-xs font-medium
  bg-error-100 text-error-800
">
  Failed
</span>

// Warning
<span className="
  inline-flex items-center
  px-2.5 py-0.5
  rounded-full
  text-xs font-medium
  bg-warning-100 text-warning-800
">
  Timeout
</span>
```

### Input

```tsx
<input
  type="text"
  className="
    w-full
    px-3 py-2
    border border-gray-300
    rounded-lg
    focus:ring-2 focus:ring-primary-500
    focus:border-transparent
    transition-all
  "
  placeholder="Enter model name"
/>
```

### Table

```tsx
<table className="w-full">
  <thead className="bg-gray-50 border-b border-gray-200">
    <tr>
      <th className="px-6 py-3 text-left text-xs font-medium text-gray-500 uppercase">
        Agent
      </th>
      <th className="px-6 py-3 text-left text-xs font-medium text-gray-500 uppercase">
        Pass Rate
      </th>
    </tr>
  </thead>
  <tbody className="bg-white divide-y divide-gray-200">
    <tr className="hover:bg-gray-50">
      <td className="px-6 py-4 text-sm text-gray-900">
        Agent-GPT4o
      </td>
      <td className="px-6 py-4 text-sm text-gray-600">
        35%
      </td>
    </tr>
  </tbody>
</table>
```

### Progress Bar

```tsx
<div className="w-full bg-gray-200 rounded-full h-2">
  <div
    className="bg-primary-600 h-2 rounded-full transition-all"
    style={{ width: '45%' }}
  />
</div>
```

### Loading Spinner

```tsx
<svg
  className="animate-spin h-5 w-5 text-primary-600"
  xmlns="http://www.w3.org/2000/svg"
  fill="none"
  viewBox="0 0 24 24"
>
  <circle
    className="opacity-25"
    cx="12"
    cy="12"
    r="10"
    stroke="currentColor"
    strokeWidth="4"
  />
  <path
    className="opacity-75"
    fill="currentColor"
    d="M4 12a8 8 0 018-8V0C5.373 0 0 5.373 0 12h4z"
  />
</svg>
```

---

## 6. Ícones

### Biblioteca
- **Lucide React**: Ícones modernos e consistentes
- **Tamanho padrão**: 20px (1.25rem)

### Ícones Principais

| Contexto | Ícone | Nome |
|----------|-------|------|
| Model | 🤖 | Bot |
| Agent | 🧠 | Brain |
| Run | ▶️ | Play |
| Success | ✅ | CheckCircle |
| Error | ❌ | XCircle |
| Warning | ⚠️ | AlertTriangle |
| Settings | ⚙️ | Settings |
| Search | 🔍 | Search |
| Filter | 🔽 | Filter |
| Export | 📥 | Download |

---

## 7. Layout

### Grid System

```css
/* Container */
.container {
  max-width: 1280px;
  margin: 0 auto;
  padding: 0 1rem;
}

/* Grid */
.grid {
  display: grid;
  gap: 1.5rem;
}

.grid-cols-2 {
  grid-template-columns: repeat(2, 1fr);
}

.grid-cols-3 {
  grid-template-columns: repeat(3, 1fr);
}
```

### Breakpoints

```css
/* Mobile first */
--screen-sm: 640px;   /* Tablet */
--screen-md: 768px;   /* Tablet landscape */
--screen-lg: 1024px;  /* Desktop */
--screen-xl: 1280px;  /* Large desktop */
```

---

## 8. Animações

### Transitions

```css
/* Padrão */
transition: all 150ms ease-in-out;

/* Hover */
transition: transform 200ms ease-in-out;

/* Loading */
@keyframes spin {
  to { transform: rotate(360deg); }
}
```

### Micro-interactions

- **Hover em botão**: Muda cor + leve elevação
- **Click em card**: Leve scale down
- **Loading**: Spinner animado
- **Success**: Fade in + check icon

---

## 9. Acessibilidade

### Contraste

- **Texto normal**: Mínimo 4.5:1
- **Texto grande**: Mínimo 3:1
- **Elementos interativos**: Mínimo 3:1

### Focus States

```css
/* Todos os elementos interativos */
:focus {
  outline: 2px solid var(--primary-500);
  outline-offset: 2px;
}
```

### ARIA Labels

```tsx
<button aria-label="Create new model">
  <PlusIcon />
</button>
```

---

## 10. Dark Mode (Futuro)

### Cores Dark

```css
/* Dark mode */
@media (prefers-color-scheme: dark) {
  --bg-primary: #111827;
  --bg-secondary: #1f2937;
  --text-primary: #f9fafb;
  --text-secondary: #d1d5db;
  --border: #374151;
}
```

---

## 11. Componentes Específicos

### Leaderboard Table

```
┌─────────────────────────────────────────────────────────┐
│ Rank │ Agent          │ Model   │ Pass@1 │ Cost    │    │
├──────┼────────────────┼─────────┼────────┼─────────┤    │
│ 🥇 1 │ Agent-GPT4o-v3 │ GPT-4o  │ 35%    │ $45.50  │    │
│ 🥈 2 │ Agent-Claude   │ Claude  │ 30%    │ $38.20  │    │
│ 🥉 3 │ Agent-Llama    │ Llama3  │ 18%    │ $0.00   │    │
└─────────────────────────────────────────────────────────┘
```

### Run Progress Card

```
┌─────────────────────────────────────────┐
│ Run #123 • Running                      │
├─────────────────────────────────────────┤
│ Progress: 150/300 (50%)                 │
│ ████████████░░░░░░░░░░░░                │
│                                         │
│ Pass Rate: 25% (38/150)                 │
│ Estimated: 1h 30min remaining           │
│ Cost so far: $22.50                     │
│                                         │
│ [View Details] [Cancel]                 │
└─────────────────────────────────────────┘
```

### Trace Viewer

```
┌─────────────────────────────────────────┐
│ Task: django__django-11001 • Failed     │
├─────────────────────────────────────────┤
│ 1. 💭 Thought                           │
│    "I need to find the bug..."          │
│                                         │
│ 2. 🔧 Action: search_file               │
│    search_file "error" main.py          │
│                                         │
│ 3. 👁️ Observation                       │
│    Found in line 42                     │
│                                         │
│ 4. 🔧 Action: edit_file                 │
│    edit 42:42 <new code>                │
│                                         │
│ 5. ❌ Error                             │
│    File not found: main.py              │
└─────────────────────────────────────────┘
```

---

## Próximos Passos

1. [ ] Criar Figma com componentes
2. [ ] Implementar em Tailwind
3. [ ] Testar acessibilidade
4. [ ] Documentar no Storybook
