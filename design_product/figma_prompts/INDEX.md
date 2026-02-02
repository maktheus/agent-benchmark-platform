# Figma Prompts - Agent Benchmark Platform

## Visão Geral

Esta pasta contém prompts detalhados para designers criarem os fluxos e interfaces no Figma **antes** da implementação. Cada prompt explica a UX, interações, estados, e componentes necessários.

## Estrutura

Cada prompt tem ~5000 caracteres e cobre:
- Contexto e objetivo da tela
- Layout e estrutura visual
- Componentes a criar (com specs)
- Estados e interações
- Responsividade
- Acessibilidade
- Design tokens
- Entregáveis esperados

## Prompts Disponíveis

### [README.md](./README.md) - Prompts Principais
Contém os primeiros 2 prompts completos:

1. **Dashboard (Home)** - Hub central da plataforma
2. **Model Registry** - Cadastro e gerenciamento de modelos

### Próximos Prompts (a criar)

3. **Agent Builder** - Interface de criação de agents
4. **Run Configuration** - Setup de benchmark runs
5. **Run Details (Live)** - Acompanhamento em tempo real
6. **Trace Viewer** - Análise detalhada de execuções
7. **Leaderboard** - Comparação de resultados

## Como Usar

1. **Designer lê o prompt** correspondente à tela
2. **Cria no Figma** seguindo as especificações
3. **Compartilha link** para review
4. **Itera** baseado em feedback
5. **Entrega** componentes e protótipo

## Design System Base

Todos os prompts referenciam o design system definido em:
- [04-DESIGN-SYSTEM.md](../04-DESIGN-SYSTEM.md)

**Cores principais:**
- Primary: #3B82F6 (blue-600)
- Success: #10B981 (green-500)
- Error: #EF4444 (red-500)
- Gray scale: 50-900

**Tipografia:**
- Font: Inter
- Sizes: 12px - 36px
- Weights: 400, 500, 600, 700

**Espaçamento:**
- Base: 4px
- Scale: 4, 8, 12, 16, 20, 24, 32, 48, 64

## Referências de Design

- **Linear**: Cards limpos e minimalistas
- **Vercel Dashboard**: Stats e métricas
- **GitHub Actions**: Run status e logs
- **Stripe Dashboard**: Forms e validação

## Entregáveis Esperados

Para cada tela, o designer deve entregar:

1. **Frames principais**
   - Desktop (1280x800)
   - Tablet (768x1024) - opcional
   - Mobile (375x667)

2. **Componentes reutilizáveis**
   - Com variants (estados)
   - Auto-layout configurado
   - Propriedades expostas

3. **Protótipo interativo**
   - Fluxo principal
   - Interações básicas (hover, click)
   - Transições suaves

4. **Specs para dev**
   - Espaçamentos
   - Cores exatas
   - Tipografia
   - Shadows

## Workflow

```
1. Ler prompt → 2. Criar no Figma → 3. Review → 4. Iterar → 5. Entregar
     ↑                                                          │
     └──────────────────────────────────────────────────────────┘
```

## Contato

Dúvidas sobre os prompts? Consulte:
- [User Flows](../03-USER-FLOWS.md) - Fluxos completos
- [Wireframes](../05-WIREFRAMES.md) - Wireframes ASCII
- [Design System](../04-DESIGN-SYSTEM.md) - Tokens e componentes
