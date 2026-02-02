# Academic Paper

## Visão Geral

Esta pasta contém o paper acadêmico sobre a plataforma Agent Benchmark, incluindo metodologia, experimentos e resultados.

## Arquivos

### [paper.tex](./paper.tex)
**Paper principal em LaTeX**

Seções:
- Abstract
- Introduction
- Related Work
- Methodology
- Implementation
- Experiments
- Discussion
- Conclusion
- References

## Como Compilar

### Usando pdflatex

```bash
cd artigo
pdflatex paper.tex
bibtex paper
pdflatex paper.tex
pdflatex paper.tex
```

### Usando Overleaf

1. Acesse [Overleaf](https://www.overleaf.com)
2. Crie novo projeto
3. Upload `paper.tex`
4. Compile

### Usando Docker

```bash
docker run --rm -v $(pwd):/data texlive/texlive pdflatex paper.tex
```

## Estrutura do Paper

### 1. Abstract
- Resumo do problema
- Contribuições principais
- Resultados chave

### 2. Introduction
- Contexto e motivação
- Desafios atuais
- Nossas contribuições

### 3. Related Work
- SWE-bench
- HumanEval, MBPP
- SWE-agent
- AutoGPT, BabyAGI

### 4. Methodology
- Arquitetura (4 componentes)
- Model abstraction layer
- Agent configuration
- Execution environment
- Evaluation metrics

### 5. Implementation
- Backend (FastAPI, Celery, PostgreSQL)
- Frontend (Astro, Tauri)

### 6. Experiments
- Model comparison (GPT-4o vs Claude vs Llama3)
- Prompt optimization (v1 → v4)
- Reproducibility study

### 7. Discussion
- Advantages
- Limitations
- Future work

### 8. Conclusion
- Summary
- Impact
- Open-source availability

## Resultados Principais

### Model Comparison (SWE-bench Lite)

| Model | Pass@1 | Avg Cost | Total Cost |
|-------|--------|----------|------------|
| GPT-4o | 35.0% | $0.15 | $45.00 |
| Claude Sonnet | 30.0% | $0.13 | $39.00 |
| Llama 3 70B | 18.0% | $0.00 | $0.00 |

### Prompt Optimization

| Version | Change | Pass@1 |
|---------|--------|--------|
| v1 | Baseline | 20.0% |
| v2 | Verify file paths | 22.0% |
| v3 | Run tests before submit | 25.0% |
| v4 | Optimized tool descriptions | 28.0% |

## Referências Principais

1. **SWE-bench** (Jimenez et al., 2023)
2. **SWE-agent** (Yang et al., 2024)
3. **GPT-4** (OpenAI, 2023)
4. **Claude 3** (Anthropic, 2024)
5. **Code Llama** (Rozière et al., 2023)

## Submissão

### Conferências Alvo

- **NeurIPS** (Neural Information Processing Systems)
- **ICML** (International Conference on Machine Learning)
- **ICLR** (International Conference on Learning Representations)
- **ACL** (Association for Computational Linguistics)

### Checklist

- [ ] Revisar metodologia
- [ ] Validar experimentos
- [ ] Adicionar figuras/tabelas
- [ ] Revisar referências
- [ ] Spell check
- [ ] Peer review interno
- [ ] Submeter

## Figuras (A Criar)

1. **Architecture Diagram**: 4 componentes principais
2. **User Flow**: First run journey
3. **Trace Example**: Step-by-step execution
4. **Performance Comparison**: Bar chart de pass rates
5. **Cost Analysis**: Scatter plot custo vs performance

## Dados Suplementares

Criar arquivo `supplementary.pdf` com:
- Prompts completos usados
- Configurações detalhadas de agents
- Logs de execução exemplo
- Código de reprodução

## Licença

Este paper é licenciado sob CC BY 4.0 (Creative Commons Attribution).

## Contato

Para questões sobre o paper:
- Email: your.email@institution.edu
- GitHub: https://github.com/your-org/agent-benchmark
