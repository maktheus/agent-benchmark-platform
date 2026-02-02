# User Personas

## Visão Geral

Identificamos 3 personas principais que se beneficiam da plataforma Agent Benchmark.

---

## Persona 1: Dr. Sarah Chen - Pesquisadora de AI

### Perfil

```
┌─────────────────────────────────────────┐
│ 👩‍🔬 Dr. Sarah Chen                      │
│ 34 anos, PhD em Computer Science       │
│ Pesquisadora em AI/ML                   │
│ Stanford University                     │
└─────────────────────────────────────────┘
```

### Background
- PhD em AI pela Stanford
- 5 anos de experiência em pesquisa
- Publicou 12 papers em NeurIPS/ICML
- Foco em coding agents e program synthesis

### Objetivos
- 🎯 Publicar paper comparando diferentes arquiteturas de agents
- 📊 Obter resultados reprodutíveis e confiáveis
- 🏆 Estabelecer novo SOTA em SWE-bench
- 📈 Conseguir funding baseado em resultados

### Frustrações
- ❌ Setup do SWE-bench é muito complexo
- ❌ Resultados variam entre execuções
- ❌ Difícil comparar com trabalhos anteriores
- ❌ Falta de transparência em outros benchmarks

### Necessidades
- ✅ Metodologia aceita pela comunidade acadêmica
- ✅ Reprodutibilidade garantida (Docker)
- ✅ Traces detalhados para análise
- ✅ Export de resultados para LaTeX/papers

### Comportamento
- **Frequência de uso**: 2-3x por semana durante pesquisa ativa
- **Tempo de sessão**: 30-60 min (análise profunda)
- **Dispositivo**: Desktop (Linux)
- **Horário**: Tarde/noite (após aulas)

### Jornada Típica

```
1. Desenvolve nova técnica de prompting
   ↓
2. Cria agent na plataforma com técnica
   ↓
3. Roda em SWE-bench verified (gold standard)
   ↓
4. Analisa traces das falhas
   ↓
5. Itera sobre técnica
   ↓
6. Exporta resultados para paper
   ↓
7. Compartilha agent_id para reprodução
```

### Citação
> "Preciso de resultados que a comunidade acadêmica aceite. Se não for reprodutível, não serve para publicar."

---

## Persona 2: Marcus Silva - Engenheiro de ML

### Perfil

```
┌─────────────────────────────────────────┐
│ 👨‍💻 Marcus Silva                        │
│ 28 anos, ML Engineer                    │
│ Senior Engineer                         │
│ Nubank (Fintech)                        │
└─────────────────────────────────────────┘
```

### Background
- 6 anos de experiência em engenharia
- 2 anos focado em ML/AI
- Responsável por escolher modelos para produção
- Trabalha com budget limitado

### Objetivos
- 💰 Escolher modelo com melhor custo-benefício
- ⚡ Tomar decisão rápida (deadline apertado)
- 📊 Justificar escolha para management
- 🔒 Garantir qualidade antes de produção

### Frustrações
- ❌ Não sabe qual modelo é melhor para seu caso
- ❌ Custos de API são imprevisíveis
- ❌ Testes manuais demoram muito
- ❌ Difícil justificar ROI sem dados

### Necessidades
- ✅ Comparação clara de custo vs performance
- ✅ Resultados rápidos (horas, não dias)
- ✅ Dashboard executivo (para apresentar)
- ✅ Suporte a modelos locais (reduzir custo)

### Comportamento
- **Frequência de uso**: Intenso por 1-2 semanas (fase de decisão)
- **Tempo de sessão**: 15-30 min (check rápido)
- **Dispositivo**: Desktop + Mobile (check progress)
- **Horário**: Horário comercial

### Jornada Típica

```
1. Recebe demanda: "Precisamos de coding agent"
   ↓
2. Cadastra 3 modelos (GPT-4o, Claude, Llama3)
   ↓
3. Cria agent padrão para cada
   ↓
4. Roda benchmark em SWE-bench-lite (rápido)
   ↓
5. Compara no leaderboard:
   - GPT-4o: 35% pass, $45/run
   - Claude: 30% pass, $38/run
   - Llama3: 18% pass, $0/run
   ↓
6. Decide: Claude (melhor custo-benefício)
   ↓
7. Apresenta resultados para manager
```

### Citação
> "Preciso de dados concretos para justificar a escolha. Não posso gastar $10k/mês sem saber se vai funcionar."

---

## Persona 3: Alex Kim - Desenvolvedor de Agents

### Perfil

```
┌─────────────────────────────────────────┐
│ 🧑‍💻 Alex Kim                            │
│ 25 anos, Software Engineer              │
│ Indie Developer                         │
│ Criando framework de agents             │
└─────────────────────────────────────────┘
```

### Background
- 3 anos de experiência em desenvolvimento
- Criando framework open-source de agents
- Ativo em comunidades de AI (Twitter, Discord)
- Busca validação da comunidade

### Objetivos
- 🚀 Iterar rápido sobre design do agent
- 🎯 Validar que mudanças melhoram performance
- 🏆 Aparecer no leaderboard (marketing)
- 📢 Compartilhar resultados na comunidade

### Frustrações
- ❌ Feedback lento (demora para rodar testes)
- ❌ Não sabe se mudança melhorou ou piorou
- ❌ Difícil debugar falhas
- ❌ Setup de benchmark é chato

### Necessidades
- ✅ Feedback rápido (minutos, não horas)
- ✅ Traces detalhados para debug
- ✅ Versionamento de agents (comparar v1 vs v2)
- ✅ Fácil de usar (sem setup complexo)

### Comportamento
- **Frequência de uso**: Diário durante desenvolvimento
- **Tempo de sessão**: 5-10 min (iteração rápida)
- **Dispositivo**: Desktop (VSCode sempre aberto)
- **Horário**: Noite/fim de semana (side project)

### Jornada Típica

```
1. Tem ideia: "E se mudar o prompt assim?"
   ↓
2. Cria agent v2 com novo prompt
   ↓
3. Roda em subset pequeno (10 tasks)
   ↓
4. Compara v1 vs v2:
   - v1: 20% pass
   - v2: 25% pass ✅
   ↓
5. Analisa traces das falhas
   ↓
6. Ajusta tools disponíveis
   ↓
7. Cria v3 e repete
   ↓
8. Quando satisfeito, roda full benchmark
   ↓
9. Compartilha no Twitter: "Meu agent bateu 30%!"
```

### Citação
> "Preciso testar 10 ideias por dia. Se demorar mais de 5 minutos para rodar, não uso."

---

## Comparação de Personas

| Aspecto | Sarah (Pesquisadora) | Marcus (Engenheiro) | Alex (Dev) |
|---------|---------------------|---------------------|------------|
| **Objetivo** | Publicar paper | Escolher modelo | Iterar rápido |
| **Frequência** | 2-3x/semana | Intenso 1-2 semanas | Diário |
| **Tempo sessão** | 30-60 min | 15-30 min | 5-10 min |
| **Prioridade** | Reprodutibilidade | ROI | Velocidade |
| **Métrica chave** | Pass@1 | Custo/performance | Feedback loop |
| **Dataset** | Verified (rigor) | Lite (rapidez) | Custom (relevante) |

## Necessidades Comuns

Todas as personas precisam de:

1. **Confiabilidade**: Resultados corretos
2. **Transparência**: Entender o que aconteceu
3. **Facilidade**: Setup simples
4. **Comparabilidade**: Benchmark padronizado

## Necessidades Únicas

### Sarah (Pesquisadora)
- Metodologia aceita academicamente
- Export para papers
- Reprodutibilidade absoluta

### Marcus (Engenheiro)
- Dashboard executivo
- Tracking de custos
- Decisão rápida

### Alex (Dev)
- Iteração ultra-rápida
- Debug detalhado
- Versionamento

## Priorização

Para MVP, focar em:

1. **Marcus** (maior volume, decisão rápida)
2. **Alex** (evangelistas, feedback rápido)
3. **Sarah** (validação acadêmica, longo prazo)

## Anti-Personas

Quem **NÃO** é nosso usuário:

❌ **Usuário casual**: Não tem necessidade de benchmark rigoroso
❌ **Empresa sem budget**: Não pode pagar custos de API
❌ **Iniciante em AI**: Precisa de ferramenta mais educacional
