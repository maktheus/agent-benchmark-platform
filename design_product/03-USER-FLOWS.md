# User Flows

## Visão Geral

Documentação dos principais fluxos de usuário na plataforma Agent Benchmark.

---

## Flow 1: First Run (Onboarding)

**Persona**: Marcus (Engenheiro ML) - Primeira vez na plataforma
**Objetivo**: Executar primeiro benchmark e ver resultados
**Tempo estimado**: 10-15 minutos

### Fluxo Completo

```mermaid
graph TD
    A[Landing Page] --> B{Tem conta?}
    B -->|Não| C[Sign Up]
    B -->|Sim| D[Login]
    C --> E[Dashboard]
    D --> E
    
    E --> F[Vê tutorial: "Create your first run"]
    F --> G[Clica "Add Model"]
    
    G --> H[Form: Add Model]
    H --> I{Qual provider?}
    I -->|OpenAI| J[Insere API key]
    I -->|Ollama| K[Insere URL local]
    
    J --> L[Test Connection]
    K --> L
    L --> M{Sucesso?}
    M -->|Não| H
    M -->|Sim| N[Model criado ✓]
    
    N --> O[Clica "Create Agent"]
    O --> P[Agent Builder]
    P --> Q[Seleciona model]
    Q --> R[Escreve system prompt]
    R --> S[Seleciona tools]
    S --> T[Preview agent config]
    T --> U[Salva agent ✓]
    
    U --> V[Clica "New Run"]
    V --> W[Run Configuration]
    W --> X[Seleciona agent]
    X --> Y[Seleciona dataset: SWE-bench-lite]
    Y --> Z[Vê estimativa: ~2h, $15]
    Z --> AA{Confirma?}
    AA -->|Não| W
    AA -->|Sim| AB[Run iniciado ✓]
    
    AB --> AC[Redirect: Run Details]
    AC --> AD[Vê progress real-time]
    AD --> AE[WebSocket: 10/300 completed]
    AE --> AF[Aguarda conclusão]
    AF --> AG[Run completed ✓]
    
    AG --> AH[Vê resultados]
    AH --> AI[Pass rate: 25%]
    AI --> AJ[Custo total: $14.50]
    AJ --> AK[Clica "View Leaderboard"]
    AK --> AL[Vê posição no ranking]
    AL --> AM[✅ Sucesso!]
```

### Pontos de Fricção

1. **API Key**: Usuário pode não ter
   - **Solução**: Link para criar conta OpenAI
   
2. **System Prompt**: Não sabe o que escrever
   - **Solução**: Templates prontos
   
3. **Custo**: Pode assustar
   - **Solução**: Mostrar comparação com alternativas

---

## Flow 2: Comparar Modelos

**Persona**: Marcus (Engenheiro ML)
**Objetivo**: Decidir entre GPT-4o e Claude
**Tempo estimado**: 5 minutos (setup) + 2h (execução)

### Fluxo Completo

```mermaid
graph TD
    A[Dashboard] --> B[Clica "Models"]
    B --> C[Vê lista: GPT-4o já cadastrado]
    C --> D[Clica "Add Model"]
    D --> E[Cadastra Claude Sonnet]
    E --> F[2 modelos prontos ✓]
    
    F --> G[Clica "Agents"]
    G --> H[Seleciona agent existente]
    H --> I[Clica "Duplicate"]
    I --> J[Muda model para Claude]
    J --> K[Salva como "Agent-Claude"]
    K --> L[2 agents prontos ✓]
    
    L --> M[Clica "New Run"]
    M --> N[Seleciona Agent-GPT4o]
    N --> O[Dataset: SWE-bench-lite]
    O --> P[Inicia Run 1]
    
    P --> Q[Clica "New Run" novamente]
    Q --> R[Seleciona Agent-Claude]
    R --> S[Dataset: SWE-bench-lite]
    S --> T[Inicia Run 2]
    
    T --> U[Aguarda ambos completarem]
    U --> V[Clica "Leaderboard"]
    V --> W[Filtra: "My Agents"]
    W --> X[Compara resultados]
    
    X --> Y{Qual melhor?}
    Y -->|GPT-4o| Z1[35% pass, $45]
    Y -->|Claude| Z2[30% pass, $38]
    
    Z1 --> AA[Decide: GPT-4o]
    Z2 --> AA
    AA --> AB[Exporta relatório]
    AB --> AC[Apresenta para manager]
    AC --> AD[✅ Decisão tomada!]
```

---

## Flow 3: Debugar Agent

**Persona**: Alex (Dev de Agents)
**Objetivo**: Entender por que agent falhou em task específica
**Tempo estimado**: 10 minutos

### Fluxo Completo

```mermaid
graph TD
    A[Dashboard] --> B[Clica "Runs"]
    B --> C[Seleciona run recente]
    C --> D[Vê lista de tasks]
    D --> E[Filtra: "Failed only"]
    E --> F[Vê task: django-11001 ❌]
    
    F --> G[Clica na task]
    G --> H[Trace Viewer]
    H --> I[Vê steps do agent]
    
    I --> J[Step 1: Thought]
    J --> K[Step 2: search_file]
    K --> L[Step 3: Observation]
    L --> M[Step 4: edit_file]
    M --> N[Step 5: Erro!]
    
    N --> O[Identifica problema]
    O --> P["Agent tentou editar arquivo errado"]
    
    P --> Q[Volta para Agent Builder]
    Q --> R[Ajusta system prompt]
    R --> S["Adiciona: Always verify file path"]
    S --> T[Salva como v2]
    
    T --> U[Cria novo run]
    U --> V[Roda apenas task que falhou]
    V --> W[Task passa ✓]
    
    W --> X[Roda full benchmark]
    X --> Y[Pass rate: 20% → 25%]
    Y --> Z[✅ Melhoria confirmada!]
```

---

## Flow 4: Publicar Resultados (Pesquisador)

**Persona**: Sarah (Pesquisadora)
**Objetivo**: Compartilhar resultados reprodutíveis
**Tempo estimado**: 15 minutos

### Fluxo Completo

```mermaid
graph TD
    A[Run completado] --> B[Clica "Export"]
    B --> C{Formato?}
    C -->|JSON| D[Download config.json]
    C -->|LaTeX| E[Download table.tex]
    C -->|CSV| F[Download results.csv]
    
    D --> G[Salva no repo GitHub]
    E --> G
    F --> G
    
    G --> H[Clica "Share"]
    H --> I[Gera link público]
    I --> J[Copia agent_id]
    
    J --> K[Adiciona no paper]
    K --> L["Agent ID: abc-123 (reprodutível)"]
    
    L --> M[Submete paper]
    M --> N[Reviewer clica link]
    N --> O[Vê resultados exatos]
    O --> P[Pode re-rodar para verificar]
    P --> Q[✅ Paper aceito!]
```

---

## Flow 5: Iterar Rapidamente (Dev)

**Persona**: Alex (Dev de Agents)
**Objetivo**: Testar 5 variações de prompt em 1 hora
**Tempo estimado**: 1 hora total

### Fluxo Completo

```mermaid
graph TD
    A[Tem ideia] --> B[Agent Builder]
    B --> C[Cria v1]
    C --> D[Quick Test: 10 tasks]
    D --> E[Resultado: 15%]
    
    E --> F[Ajusta prompt]
    F --> G[Cria v2]
    G --> H[Quick Test: 10 tasks]
    H --> I[Resultado: 18%]
    
    I --> J[Ajusta tools]
    J --> K[Cria v3]
    K --> L[Quick Test: 10 tasks]
    L --> M[Resultado: 20%]
    
    M --> N[Ajusta policy]
    N --> O[Cria v4]
    O --> P[Quick Test: 10 tasks]
    P --> Q[Resultado: 22%]
    
    Q --> R[Combina melhorias]
    R --> S[Cria v5]
    S --> T[Quick Test: 10 tasks]
    T --> U[Resultado: 25%]
    
    U --> V{Satisfeito?}
    V -->|Não| F
    V -->|Sim| W[Full Benchmark]
    W --> X[300 tasks]
    X --> Y[Resultado final: 24%]
    Y --> Z[✅ Compartilha no Twitter!]
```

---

## Navegação Principal

### Menu Principal (Sidebar)

```
┌─────────────────────┐
│ 🏠 Dashboard        │
│ 🤖 Models           │
│ 🧠 Agents           │
│ ▶️  Runs            │
│ 🏆 Leaderboard      │
│ 📊 Analytics        │
│ ⚙️  Settings        │
└─────────────────────┘
```

### Breadcrumbs

```
Home > Runs > Run #123 > Task django-11001
```

---

## Estados de Loading

### 1. Criando Model
```
Testing connection...
⏳ Validating API key
⏳ Detecting capabilities
✅ Model created!
```

### 2. Executando Run
```
Starting run...
⏳ Loading dataset (300 tasks)
⏳ Spawning workers (4 parallel)
▶️  Running... (45/300 completed)
⏳ Estimated time: 1h 30min
```

### 3. Gerando Resultados
```
Finalizing...
⏳ Aggregating results
⏳ Calculating metrics
⏳ Updating leaderboard
✅ Run completed!
```

---

## Error States

### 1. API Key Inválida
```
❌ Error: Invalid API key
   
   Please check your API key and try again.
   [Get API Key] [Retry]
```

### 2. Run Falhou
```
❌ Run failed
   
   Task timeout after 10 minutes.
   
   [View Logs] [Retry] [Contact Support]
```

### 3. Sem Créditos
```
⚠️  Insufficient credits
   
   This run costs $15 but you have $5.
   
   [Add Credits] [Choose Smaller Dataset]
```

---

## Métricas de Sucesso por Flow

| Flow | Métrica | Target |
|------|---------|--------|
| First Run | Completion rate | > 80% |
| First Run | Time to complete | < 15 min |
| Comparar Modelos | Setup time | < 5 min |
| Debugar Agent | Time to insight | < 10 min |
| Publicar Resultados | Export success | 100% |
| Iterar Rapidamente | Iterations/hour | > 5 |

---

## Próximos Passos

1. ✅ Validar flows com usuários beta
2. [ ] Criar protótipos interativos
3. [ ] Testar usabilidade
4. [ ] Iterar baseado em feedback
