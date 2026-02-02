# UX Testing Strategy

## Visão Geral

Estratégia completa de testes de usabilidade e experiência do usuário para validar design e fluxos.

---

## 1. Objetivos de Teste

### Primários
- ✅ Usuários conseguem completar first run sem ajuda
- ✅ Tempo para criar primeiro agent < 10 minutos
- ✅ Taxa de erro em formulários < 5%
- ✅ NPS (Net Promoter Score) > 50

### Secundários
- ✅ Usuários entendem métricas (pass rate, custo)
- ✅ Traces são úteis para debug
- ✅ Leaderboard é claro e comparável

---

## 2. Métodos de Teste

### 2.1 Usability Testing (Moderado)

**Quando**: Antes de implementar
**Participantes**: 5-8 usuários por persona
**Duração**: 60 minutos por sessão

**Tarefas:**

1. **First Run**
   - "Cadastre um modelo OpenAI"
   - "Crie um agent"
   - "Execute um benchmark em 10 tasks"
   - Métrica: Taxa de sucesso, tempo, erros

2. **Comparar Modelos**
   - "Compare GPT-4o vs Claude"
   - "Decida qual é melhor"
   - Métrica: Confiança na decisão (1-5)

3. **Debug Agent**
   - "Encontre por que task X falhou"
   - "Ajuste o agent"
   - Métrica: Tempo para insight, sucesso

**Protocolo:**
```
1. Introdução (5 min)
   - Explicar objetivo
   - Pedir para pensar em voz alta
   
2. Tarefas (40 min)
   - Observar sem interferir
   - Anotar frustrações
   - Perguntar "por que?" quando hesitar
   
3. Debrief (15 min)
   - O que foi fácil/difícil?
   - O que mudaria?
   - Usaria novamente?
```

### 2.2 A/B Testing

**Quando**: Após implementar MVP
**Método**: Split traffic 50/50

**Testes Planejados:**

| Teste | Variante A | Variante B | Métrica |
|-------|-----------|-----------|---------|
| **CTA Button** | "Create Run" | "Start Benchmark" | Click rate |
| **Onboarding** | Tutorial modal | Inline hints | Completion rate |
| **Pricing** | Show before run | Show after run | Conversion |

### 2.3 Heatmaps & Session Recording

**Ferramentas**: Hotjar, PostHog
**Métricas**:
- Onde usuários clicam mais
- Onde scrollam
- Onde abandonam

### 2.4 Surveys

**NPS Survey** (após 3 runs):
```
Em uma escala de 0-10, quão provável você recomendaria 
Agent Benchmark para um colega?

[0] [1] [2] [3] [4] [5] [6] [7] [8] [9] [10]

Por quê? _________________________________
```

**Feature Request** (mensal):
```
Qual feature você mais gostaria de ver?
○ Mais datasets (HumanEval, MBPP)
○ Custom benchmarks
○ Multi-agent collaboration
○ Fine-tuning integration
○ Outro: _______________
```

---

## 3. Testes E2E de Produto

### 3.1 Smoke Tests (Críticos)

```typescript
// tests/e2e/smoke.spec.ts
import { test, expect } from '@playwright/test';

test.describe('Smoke Tests', () => {
  test('should load homepage', async ({ page }) => {
    await page.goto('/');
    await expect(page.locator('h1')).toContainText('Agent Benchmark');
  });
  
  test('should navigate to models page', async ({ page }) => {
    await page.goto('/');
    await page.click('text=Models');
    await expect(page).toHaveURL('/models');
  });
  
  test('should show leaderboard', async ({ page }) => {
    await page.goto('/leaderboard');
    await expect(page.locator('table')).toBeVisible();
  });
});
```

### 3.2 Critical User Journeys

```typescript
// tests/e2e/first-run.spec.ts
test('First Run Journey', async ({ page }) => {
  // 1. Create model
  await page.goto('/models');
  await page.click('text=Add Model');
  await page.fill('input[name="name"]', 'Test GPT');
  await page.selectOption('select[name="provider"]', 'openai');
  await page.fill('input[name="api_key"]', process.env.TEST_API_KEY);
  await page.click('button:has-text("Save")');
  
  // Verify model created
  await expect(page.locator('text=Test GPT')).toBeVisible();
  
  // 2. Create agent
  await page.goto('/agents/new');
  await page.fill('input[name="name"]', 'Test Agent');
  await page.selectOption('select[name="model_id"]', 'Test GPT');
  await page.fill('textarea[name="system_prompt"]', 'You are a test agent');
  await page.check('input[value="search"]');
  await page.check('input[value="edit"]');
  await page.click('button:has-text("Save")');
  
  // Verify agent created
  await expect(page.locator('text=Test Agent')).toBeVisible();
  
  // 3. Create run
  await page.goto('/runs/new');
  await page.selectOption('select[name="agent_id"]', 'Test Agent');
  await page.check('input[value="swe-bench-lite"]');
  
  // Verify cost estimate shown
  await expect(page.locator('text=Cost Estimate')).toBeVisible();
  
  await page.click('button:has-text("Start Run")');
  
  // Verify redirected to run details
  await expect(page).toHaveURL(/\/runs\/[a-z0-9-]+/);
  await expect(page.locator('text=Running')).toBeVisible();
});
```

### 3.3 Error Scenarios

```typescript
// tests/e2e/errors.spec.ts
test('should handle invalid API key', async ({ page }) => {
  await page.goto('/models/new');
  await page.fill('input[name="api_key"]', 'invalid-key');
  await page.click('button:has-text("Test Connection")');
  
  // Verify error message
  await expect(page.locator('text=Invalid API key')).toBeVisible();
});

test('should handle run failure', async ({ page }) => {
  // Mock API to return error
  await page.route('**/api/runs', route => {
    route.fulfill({
      status: 500,
      body: JSON.stringify({ error: 'Internal server error' })
    });
  });
  
  await page.goto('/runs/new');
  await page.click('button:has-text("Start Run")');
  
  // Verify error handling
  await expect(page.locator('text=Error')).toBeVisible();
});
```

### 3.4 Performance Tests

```typescript
// tests/e2e/performance.spec.ts
test('leaderboard should load in < 2s', async ({ page }) => {
  const start = Date.now();
  await page.goto('/leaderboard');
  await page.waitForSelector('table');
  const duration = Date.now() - start;
  
  expect(duration).toBeLessThan(2000);
});

test('run details should update real-time', async ({ page }) => {
  await page.goto('/runs/test-run-id');
  
  // Wait for WebSocket connection
  await page.waitForSelector('text=Running');
  
  // Verify progress updates
  const initialProgress = await page.locator('[data-testid="progress"]').textContent();
  
  // Wait 5 seconds
  await page.waitForTimeout(5000);
  
  const updatedProgress = await page.locator('[data-testid="progress"]').textContent();
  
  // Progress should have changed
  expect(updatedProgress).not.toBe(initialProgress);
});
```

---

## 4. Métricas de Sucesso

### 4.1 Task Success Rate

| Task | Target | Measurement |
|------|--------|-------------|
| Create model | > 95% | % que completam sem erro |
| Create agent | > 90% | % que completam sem ajuda |
| Start run | > 85% | % que chegam até "Start Run" |
| Debug task | > 70% | % que identificam problema |

### 4.2 Time on Task

| Task | Target | Measurement |
|------|--------|-------------|
| First model | < 3 min | Tempo médio |
| First agent | < 7 min | Tempo médio |
| First run | < 10 min | Tempo médio |

### 4.3 Error Rate

| Error Type | Target | Measurement |
|-----------|--------|-------------|
| Form validation | < 5% | % de submits com erro |
| API errors | < 2% | % de requests que falham |
| Timeout | < 1% | % de runs que timeout |

### 4.4 Satisfaction

| Metric | Target | Measurement |
|--------|--------|-------------|
| NPS | > 50 | Survey após 3 runs |
| Retention | > 60% | % que voltam em 7 dias |
| Referral | > 30% | % que compartilham |

---

## 5. Teste de Acessibilidade

### 5.1 WCAG 2.1 Compliance

**Level AA Requirements:**

- ✅ Contraste mínimo 4.5:1 (texto)
- ✅ Contraste mínimo 3:1 (UI elements)
- ✅ Navegação por teclado
- ✅ Screen reader support
- ✅ Focus indicators visíveis

**Ferramentas:**
- axe DevTools
- WAVE
- Lighthouse

### 5.2 Keyboard Navigation

```typescript
// tests/e2e/accessibility.spec.ts
test('should navigate with keyboard', async ({ page }) => {
  await page.goto('/');
  
  // Tab through interactive elements
  await page.keyboard.press('Tab'); // Logo
  await page.keyboard.press('Tab'); // Models link
  await page.keyboard.press('Tab'); // Agents link
  await page.keyboard.press('Tab'); // Runs link
  
  // Verify focus visible
  const focused = await page.locator(':focus');
  await expect(focused).toHaveCSS('outline', /2px solid/);
  
  // Press Enter to navigate
  await page.keyboard.press('Enter');
  await expect(page).toHaveURL('/models');
});
```

---

## 6. Mobile Testing

### 6.1 Responsive Breakpoints

| Device | Viewport | Tests |
|--------|----------|-------|
| Mobile | 375x667 | Navigation, forms |
| Tablet | 768x1024 | Tables, charts |
| Desktop | 1920x1080 | Full layout |

### 6.2 Touch Interactions

```typescript
test('should work on mobile', async ({ page }) => {
  await page.setViewportSize({ width: 375, height: 667 });
  await page.goto('/');
  
  // Tap hamburger menu
  await page.tap('[aria-label="Menu"]');
  
  // Verify menu opens
  await expect(page.locator('nav')).toBeVisible();
  
  // Swipe to close (if implemented)
  // await page.touchscreen.swipe(...)
});
```

---

## 7. Beta Testing Program

### 7.1 Recrutamento

**Critérios:**
- 3 pesquisadores (Sarah persona)
- 4 engenheiros ML (Marcus persona)
- 3 devs de agents (Alex persona)

**Processo:**
1. Application form
2. Screening call (15 min)
3. Onboarding session (30 min)
4. 2 semanas de uso
5. Exit interview (45 min)

### 7.2 Feedback Collection

**Durante uso:**
- Hotjar recordings
- Bug reports (GitHub issues)
- Feature requests (Canny)

**Após 2 semanas:**
- Survey detalhado
- 1-on-1 interview
- NPS score

---

## 8. Continuous Testing

### 8.1 Automated E2E (CI/CD)

```yaml
# .github/workflows/e2e.yml
name: E2E Tests

on: [push, pull_request]

jobs:
  test:
    runs-on: ubuntu-latest
    steps:
      - uses: actions/checkout@v3
      - uses: actions/setup-node@v3
      
      - name: Install dependencies
        run: npm ci
      
      - name: Install Playwright
        run: npx playwright install
      
      - name: Run E2E tests
        run: npm run test:e2e
      
      - name: Upload screenshots
        if: failure()
        uses: actions/upload-artifact@v3
        with:
          name: screenshots
          path: test-results/
```

### 8.2 Monitoring em Produção

**Ferramentas:**
- Sentry (error tracking)
- PostHog (analytics)
- Hotjar (session replay)

**Alertas:**
- Error rate > 5%
- Page load > 3s
- API latency > 500ms

---

## 9. Iteration Cycle

```
1. Design → 2. Prototype → 3. Test → 4. Analyze → 5. Iterate
     ↑                                                 │
     └─────────────────────────────────────────────────┘
```

**Cadência:**
- Sprint 1: Design + Prototype
- Sprint 2: Implement + Test
- Sprint 3: Analyze + Iterate
- Repeat

---

## Próximos Passos

1. [ ] Recrutar beta testers
2. [ ] Implementar E2E tests
3. [ ] Setup analytics (PostHog)
4. [ ] Rodar usability tests
5. [ ] Iterar baseado em feedback
