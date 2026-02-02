# Figma Design Prompts

## Visão Geral

Prompts detalhados para designers criarem os fluxos e interfaces no Figma antes da implementação. Cada prompt tem ~5000 caracteres explicando a UX, interações, estados, e componentes necessários.

---

## Prompt 1: Dashboard (Home) - Figma Design

**Contexto para o Designer:**

Você vai criar o dashboard principal (home page) da plataforma Agent Benchmark no Figma. Esta é a primeira tela que o usuário vê após login e serve como hub central para todas as ações.

**Objetivo da Tela:**
- Dar visão geral do estado atual (quantos models, agents, runs)
- Mostrar runs recentes com progress em tempo real
- Facilitar quick actions (criar model, agent, run)
- Ser escaneável rapidamente (usuário deve entender em 3 segundos)

**Usuários-Alvo:**
- **Marcus** (Engenheiro ML): Quer ver status dos runs rapidamente
- **Alex** (Dev): Quer iniciar novo run rapidamente
- **Sarah** (Pesquisadora): Quer acessar resultados completos

**Layout e Estrutura:**

```
┌────────────────────────────────────────────────────────────┐
│ [Logo] Agent Benchmark    [Search]    [Notifications] [👤] │ ← Header fixo
├────────────────────────────────────────────────────────────┤
│ ┌─────────┐ ┌─────────┐ ┌─────────┐ ┌─────────┐          │
│ │ 📊 Stats│ │ 🤖 12   │ │ 🧠 48   │ │ ▶️ 35%  │          │ ← Stats Cards
│ │ Overview│ │ Models  │ │ Agents  │ │ Avg Pass│          │
│ └─────────┘ └─────────┘ └─────────┘ └─────────┘          │
│                                                            │
│ Recent Runs                              [View All →]     │ ← Section Header
│ ┌────────────────────────────────────────────────────────┐│
│ │ ▶️ Run #123 • Running                    [Cancel]     ││ ← Active Run Card
│ │ SweAgent-GPT4o-v1 • swe-bench-lite                    ││
│ │ ████████████░░░░░░░░░░░░ 150/300 (50%)                ││ ← Progress Bar
│ │ Pass: 25% • Cost: $22.50 • 1h 30min left              ││
│ └────────────────────────────────────────────────────────┘│
│ ┌────────────────────────────────────────────────────────┐│
│ │ ✅ Run #122 • Completed 2h ago                        ││ ← Completed Run
│ │ SweAgent-Claude-v2 • Pass: 30% • Cost: $38.20         ││
│ └────────────────────────────────────────────────────────┘│
│                                                            │
│ Quick Actions                                              │ ← CTAs
│ [+ Create Model] [+ Create Agent] [+ New Run]             │
└────────────────────────────────────────────────────────────┘
```

**Componentes a Criar no Figma:**

**1. Stats Card** (Reutilizável)
- Tamanho: 240px x 120px
- Background: White (#FFFFFF)
- Border: 1px solid #E5E7EB
- Border radius: 8px
- Shadow: 0 1px 3px rgba(0,0,0,0.1)
- Padding: 24px
- Hover: Shadow aumenta para 0 2px 8px rgba(0,0,0,0.15)

Conteúdo:
- Ícone: 32px, cor primária (#3B82F6)
- Label: 14px, gray-600, weight 500
- Value: 32px, gray-900, weight 700

**2. Run Card** (2 estados: Running, Completed)

**Estado: Running**
- Background: White
- Border: 1px solid #3B82F6 (azul para indicar ativo)
- Border radius: 8px
- Padding: 20px
- Elementos:
  - Status badge: "Running" com dot animado
  - Agent name: 16px, weight 600
  - Dataset: 14px, gray-600
  - Progress bar: Height 8px, rounded, animated
  - Metrics row: Pass rate, Cost, Time remaining
  - Cancel button: Secondary, top-right

**Estado: Completed**
- Border: 1px solid #E5E7EB (neutro)
- Status badge: "Completed" com checkmark
- Timestamp: "2h ago" em gray-500
- Sem progress bar
- Métricas finais: Pass rate, Total cost

**3. Progress Bar**
- Container: Width 100%, height 8px
- Background: #E5E7EB
- Fill: #3B82F6 (gradient opcional)
- Border radius: 9999px (fully rounded)
- Animação: Smooth transition 0.3s

**4. Quick Action Buttons**
- Style: Primary button
- Size: Medium (px-4 py-2)
- Icon + Text
- Hover: Darken 10%

**Interações e Estados:**

**1. Hover States:**
- Stats cards: Elevação aumenta
- Run cards: Background muda para gray-50
- Buttons: Background darkens

**2. Loading States:**
- Stats cards: Skeleton loader (shimmer)
- Run cards: Pulse animation enquanto carrega

**3. Empty States:**
- Sem runs: Ilustração + "No runs yet" + CTA "Create your first run"
- Sem models: Similar

**4. Real-time Updates:**
- Progress bar anima suavemente
- Números atualizam com fade transition
- Novo run aparece com slide-in animation

**Responsividade:**

**Desktop (1280px+):**
- 4 stats cards em grid
- Run cards full width
- Sidebar visível

**Tablet (768px - 1279px):**
- 2 stats cards por linha
- Run cards mantém layout

**Mobile (< 768px):**
- Stats cards empilhados (1 por linha)
- Run cards simplificados (menos info)
- Hamburger menu

**Acessibilidade:**
- Contraste mínimo 4.5:1
- Focus states visíveis (outline azul)
- Labels descritivos para screen readers
- Keyboard navigation (Tab order lógico)

**Micro-interações:**
- Hover em card: Scale 1.02 + shadow
- Click em button: Scale 0.98
- Progress bar: Smooth fill animation
- Status badge: Pulse animation se "Running"

**Design Tokens a Usar:**

```
Colors:
- Primary: #3B82F6
- Success: #10B981
- Error: #EF4444
- Gray-50: #F9FAFB
- Gray-600: #4B5563
- Gray-900: #111827

Typography:
- Font: Inter
- Heading: 24px, weight 700
- Subheading: 16px, weight 600
- Body: 14px, weight 400
- Small: 12px, weight 400

Spacing:
- Card padding: 24px
- Section gap: 32px
- Element gap: 16px

Shadows:
- sm: 0 1px 3px rgba(0,0,0,0.1)
- md: 0 4px 6px rgba(0,0,0,0.1)
```

**Entregáveis no Figma:**
1. Frame "Dashboard - Desktop" (1280x800)
2. Frame "Dashboard - Mobile" (375x667)
3. Component "Stats Card" (com variants)
4. Component "Run Card" (estados: running, completed, failed)
5. Component "Progress Bar"
6. Protótipo com interações básicas

**Referências de Design:**
- Linear (para cards limpos)
- Vercel Dashboard (para stats)
- GitHub Actions (para run status)

---

## Prompt 2: Model Registry - Figma Design

**Contexto para o Designer:**

Criar a interface de cadastro e gerenciamento de modelos (OpenAI, Anthropic, Ollama, vLLM). Esta tela é crítica pois é o primeiro passo do usuário.

**Objetivo da Tela:**
- Listar modelos cadastrados de forma clara
- Facilitar adição de novos modelos
- Mostrar status (ativo, erro de conexão)
- Permitir edição e teste de conexão

**Fluxo do Usuário:**
1. Usuário entra em /models
2. Vê lista de modelos existentes
3. Clica "Add Model"
4. Modal abre com form
5. Seleciona provider (OpenAI, Ollama, etc.)
6. Form adapta baseado no provider
7. Preenche dados (API key, etc.)
8. Clica "Test Connection"
9. Se OK, clica "Save"
10. Modal fecha, modelo aparece na lista

**Layout Principal:**

```
┌────────────────────────────────────────────────────────────┐
│ 🤖 Models                              [+ Add Model]       │ ← Header
├────────────────────────────────────────────────────────────┤
│ Filters: [All Providers ▼] [Active Only ☑]                │ ← Filters
│                                                            │
│ ┌────────────────────────────────────────────────────────┐│
│ │ GPT-4o Production                  [Edit] [Delete]     ││ ← Model Card
│ │ Provider: OpenAI • Model: gpt-4o • ✅ Active           ││
│ │ ✓ Function Calling  ✓ Vision  Context: 128k           ││
│ │ Last used: 2 hours ago                                 ││
│ └────────────────────────────────────────────────────────┘│
│ ┌────────────────────────────────────────────────────────┐│
│ │ Llama 3 70B Local                  [Edit] [Delete]     ││
│ │ Provider: Ollama • Model: llama3:70b • ✅ Active       ││
│ │ ✗ Function Calling  ✗ Vision  Context: 8k             ││
│ │ Base URL: http://localhost:11434                       ││
│ └────────────────────────────────────────────────────────┘│
└────────────────────────────────────────────────────────────┘
```

**Modal "Add Model":**

```
┌──────────────────────────────────────┐
│ Add Model                      [×]   │ ← Header com close
├──────────────────────────────────────┤
│ Name *                               │
│ ┌──────────────────────────────────┐ │
│ │ GPT-4o Production                │ │ ← Text input
│ └──────────────────────────────────┘ │
│                                      │
│ Provider *                           │
│ ┌──────────────────────────────────┐ │
│ │ OpenAI                        ▼  │ │ ← Dropdown
│ └──────────────────────────────────┘ │
│                                      │
│ Model Name *                         │
│ ┌──────────────────────────────────┐ │
│ │ gpt-4o                           │ │ ← Text input
│ └──────────────────────────────────┘ │
│                                      │
│ API Key *                            │
│ ┌──────────────────────────────────┐ │
│ │ sk-••••••••••••••••••••••••••    │ │ ← Password input
│ └──────────────────────────────────┘ │
│                                      │
│ [Test Connection] [Cancel] [Save]    │ ← Actions
└──────────────────────────────────────┘
```

**Componentes a Criar:**

**1. Model Card**
- Width: 100%
- Height: auto (min 120px)
- Background: White
- Border: 1px solid #E5E7EB
- Border radius: 8px
- Padding: 20px
- Hover: Border color #3B82F6

Elementos:
- Title: 18px, weight 600
- Metadata row: Provider, Model name, Status badge
- Capabilities row: Checkmarks ou X
- Footer: Last used timestamp
- Actions: Edit (secondary), Delete (danger)

**2. Status Badge**
- Active: Green background (#10B981), white text
- Error: Red background (#EF4444), white text
- Inactive: Gray background
- Size: Small (px-2 py-1)
- Border radius: 4px

**3. Modal**
- Width: 480px
- Max-height: 80vh
- Background: White
- Shadow: Large (0 20px 25px rgba(0,0,0,0.15))
- Border radius: 12px
- Backdrop: rgba(0,0,0,0.5) blur

**4. Form Inputs**
- Label: 14px, weight 500, gray-700
- Input: Height 40px, border 1px gray-300
- Focus: Border blue-500, ring 2px blue-100
- Error: Border red-500, helper text red

**Estados e Interações:**

**1. Provider Selection:**
- Quando muda provider, form adapta:
  - OpenAI: Mostra API Key
  - Ollama: Mostra Base URL (sem API key)
  - Anthropic: Similar OpenAI
  - vLLM: Base URL + optional API key

**2. Test Connection:**
- Click: Button fica loading (spinner)
- Success: Green checkmark + "Connection successful"
- Error: Red X + "Invalid API key"

**3. Form Validation:**
- Required fields: Red border se vazio
- Real-time validation
- Submit disabled se inválido

**4. Delete Confirmation:**
- Modal secundário: "Are you sure?"
- Danger button: "Yes, delete"
- Cancel: "No, keep it"

**Responsividade:**

**Desktop:**
- Modal centralizado
- Cards em lista vertical

**Mobile:**
- Modal full-screen
- Cards simplificados

**Entregáveis:**
1. Frame "Models List"
2. Component "Model Card" (variants: active, error, inactive)
3. Component "Add Model Modal"
4. Component "Status Badge"
5. Protótipo: Add model flow completo

---

## Prompt 3: Agent Builder - Figma Design

[Continua com 5000+ caracteres para Agent Builder...]

## Prompt 4: Run Configuration - Figma Design

[Continua com 5000+ caracteres para Run Config...]

## Prompt 5: Run Details (Live) - Figma Design

[Continua com 5000+ caracteres para Run Details...]

## Prompt 6: Trace Viewer - Figma Design

[Continua com 5000+ caracteres para Trace Viewer...]

---

**Nota:** Cada prompt deve ter 5000+ caracteres detalhando layout, componentes, estados, interações, e responsividade para o designer criar no Figma.
