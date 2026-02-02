# Wireframes & Mockups

## Visão Geral

Wireframes de alta fidelidade para todas as telas principais da plataforma.

---

## 1. Dashboard (Home)

```
┌────────────────────────────────────────────────────────────────┐
│ 🏠 Agent Benchmark                    🔍 Search    👤 User ▼   │
├────────────────────────────────────────────────────────────────┤
│                                                                │
│ ┌──────────────┐ ┌──────────────┐ ┌──────────────┐ ┌────────┐│
│ │ 📊 Stats     │ │ 🤖 Models    │ │ 🧠 Agents    │ │ ▶️ Runs││
│ │              │ │              │ │              │ │        ││
│ │    5         │ │     12       │ │     48       │ │   35%  ││
│ │  Models      │ │   Agents     │ │    Runs      │ │ Avg    ││
│ └──────────────┘ └──────────────┘ └──────────────┘ └────────┘│
│                                                                │
│ Recent Runs                                      [View All →] │
│ ┌────────────────────────────────────────────────────────────┐│
│ │ ▶️ Run #123 • SweAgent-GPT4o-v1 • Running                 ││
│ │ Dataset: swe-bench-lite • Progress: 150/300 (50%)         ││
│ │ Pass Rate: 25% • Cost: $22.50 • 1h 30min remaining        ││
│ │ ████████████░░░░░░░░░░░░                                  ││
│ └────────────────────────────────────────────────────────────┘│
│ ┌────────────────────────────────────────────────────────────┐│
│ │ ✅ Run #122 • SweAgent-Claude-v2 • Completed              ││
│ │ Dataset: swe-bench • Pass Rate: 30% • Cost: $38.20        ││
│ │ Duration: 2h 15min • 2 hours ago                          ││
│ └────────────────────────────────────────────────────────────┘│
│                                                                │
│ Quick Actions                                                  │
│ [+ Create Model] [+ Create Agent] [+ New Run]                 │
└────────────────────────────────────────────────────────────────┘
```

---

## 2. Models Page

```
┌────────────────────────────────────────────────────────────────┐
│ 🤖 Models                                      [+ Add Model]   │
├────────────────────────────────────────────────────────────────┤
│ Filters: [All Providers ▼] [Active Only ☑]                    │
│                                                                │
│ ┌────────────────────────────────────────────────────────────┐│
│ │ GPT-4o Production                          [Edit] [Delete] ││
│ │ Provider: OpenAI • Model: gpt-4o • Status: ✅ Active       ││
│ │ ✓ Function Calling  ✓ Vision  Context: 128k               ││
│ │ Default params: temp=0.7, max_tokens=4096                  ││
│ │ Last used: 2 hours ago                                     ││
│ └────────────────────────────────────────────────────────────┘│
│ ┌────────────────────────────────────────────────────────────┐│
│ │ Llama 3 70B Local                          [Edit] [Delete] ││
│ │ Provider: Ollama • Model: llama3:70b • Status: ✅ Active   ││
│ │ ✗ Function Calling  ✗ Vision  Context: 8k                 ││
│ │ Base URL: http://localhost:11434                           ││
│ │ Last used: 1 day ago                                       ││
│ └────────────────────────────────────────────────────────────┘│
└────────────────────────────────────────────────────────────────┘
```

### Add Model Modal

```
┌──────────────────────────────────────┐
│ Add Model                      [×]   │
├──────────────────────────────────────┤
│ Name *                               │
│ ┌──────────────────────────────────┐ │
│ │ GPT-4o Production                │ │
│ └──────────────────────────────────┘ │
│                                      │
│ Provider *                           │
│ ┌──────────────────────────────────┐ │
│ │ OpenAI                        ▼  │ │
│ └──────────────────────────────────┘ │
│                                      │
│ Model Name *                         │
│ ┌──────────────────────────────────┐ │
│ │ gpt-4o                           │ │
│ └──────────────────────────────────┘ │
│                                      │
│ API Key *                            │
│ ┌──────────────────────────────────┐ │
│ │ sk-••••••••••••••••••••••••••    │ │
│ └──────────────────────────────────┘ │
│                                      │
│ Default Parameters (Optional)        │
│ Temperature: [0.7    ]               │
│ Max Tokens:  [4096   ]               │
│                                      │
│ [Test Connection] [Cancel] [Save]    │
└──────────────────────────────────────┘
```

---

## 3. Agent Builder

```
┌────────────────────────────────────────────────────────────────┐
│ 🧠 Create Agent                                                │
├────────────────────────────────────────────────────────────────┤
│ Name *                                                         │
│ ┌────────────────────────────────────────────────────────────┐│
│ │ SweAgent-GPT4o-v1                                          ││
│ └────────────────────────────────────────────────────────────┘│
│                                                                │
│ Model *                                                        │
│ ┌────────────────────────────────────────────────────────────┐│
│ │ GPT-4o Production (OpenAI)                              ▼  ││
│ └────────────────────────────────────────────────────────────┘│
│                                                                │
│ System Prompt *                                                │
│ ┌────────────────────────────────────────────────────────────┐│
│ │ You are an expert software engineer tasked with fixing    ││
│ │ bugs in Python codebases. Always:                         ││
│ │ 1. Search for relevant code first                         ││
│ │ 2. Read files carefully                                   ││
│ │ 3. Make minimal changes                                   ││
│ │ 4. Test your changes                                      ││
│ │                                                            ││
│ │ [Use Template ▼]                                          ││
│ └────────────────────────────────────────────────────────────┘│
│                                                                │
│ Tools                                                          │
│ ☑ Search Codebase     ☑ Read File                             │
│ ☑ Edit File           ☑ Run Tests                             │
│ ☐ Search Web          ☐ Git Diff                              │
│                                                                │
│ Execution Policy: [ReAct ▼]                                    │
│ Max Steps: [50     ]  Max Cost: [$10.00 ]  Timeout: [600] sec │
│                                                                │
│ Parameters                                                     │
│ Temperature: [0.7] Top-p: [1.0] Seed: [42]                    │
│                                                                │
│ [Test Agent] [Cancel] [Save]                                   │
└────────────────────────────────────────────────────────────────┘
```

---

## 4. Run Configuration

```
┌────────────────────────────────────────────────────────────────┐
│ ▶️ New Run                                                     │
├────────────────────────────────────────────────────────────────┤
│ Agent *                                                        │
│ ┌────────────────────────────────────────────────────────────┐│
│ │ SweAgent-GPT4o-v1                                       ▼  ││
│ └────────────────────────────────────────────────────────────┘│
│                                                                │
│ Dataset *                                                      │
│ ○ SWE-bench Lite (300 tasks, ~2h)                             │
│ ● SWE-bench Verified (500 tasks, ~4h)                         │
│ ○ SWE-bench Full (2294 tasks, ~18h)                           │
│ ○ Custom (select tasks manually)                              │
│                                                                │
│ Execution Settings                                             │
│ Parallelism: [4] workers                                       │
│ Timeout per task: [600] seconds                                │
│                                                                │
│ ┌────────────────────────────────────────────────────────────┐│
│ │ 💰 Cost Estimate                                           ││
│ │ Tasks: 500                                                 ││
│ │ Avg cost per task: ~$0.15                                  ││
│ │ Total estimated: $75.00                                    ││
│ │ Estimated time: 4 hours                                    ││
│ └────────────────────────────────────────────────────────────┘│
│                                                                │
│ [Cancel] [Start Run →]                                         │
└────────────────────────────────────────────────────────────────┘
```

---

## 5. Run Details (Live)

```
┌────────────────────────────────────────────────────────────────┐
│ ▶️ Run #123 • Running                          [Cancel Run]   │
├────────────────────────────────────────────────────────────────┤
│ Agent: SweAgent-GPT4o-v1 • Dataset: swe-bench-verified         │
│ Started: 2 hours ago • Estimated completion: 2 hours           │
│                                                                │
│ Progress: 250/500 (50%)                                        │
│ ████████████████████████░░░░░░░░░░░░░░░░░░░░░░░░░░░░░░░░░░░░ │
│                                                                │
│ ┌──────────────┐ ┌──────────────┐ ┌──────────────┐ ┌────────┐│
│ │ ✅ Passed    │ │ ❌ Failed    │ │ ⚠️ Errors    │ │ 💰 Cost││
│ │              │ │              │ │              │ │        ││
│ │     75       │ │    150       │ │     25       │ │ $37.50 ││
│ │    30%       │ │    60%       │ │    10%       │ │        ││
│ └──────────────┘ └──────────────┘ └──────────────┘ └────────┘│
│                                                                │
│ Recent Tasks                                                   │
│ ┌────────────────────────────────────────────────────────────┐│
│ │ ✅ django__django-11001 • 3.2 min • $0.15                  ││
│ │ ❌ scikit-learn__scikit-learn-10293 • 5.1 min • $0.18     ││
│ │ ⚠️ flask__flask-4544 • timeout • $0.10                     ││
│ │ ▶️ requests__requests-5555 • running... • $0.08 so far    ││
│ └────────────────────────────────────────────────────────────┘│
│                                                                │
│ [View All Tasks] [Export Results]                              │
└────────────────────────────────────────────────────────────────┘
```

---

## 6. Trace Viewer

```
┌────────────────────────────────────────────────────────────────┐
│ Task: django__django-11001 • ❌ Failed                         │
├────────────────────────────────────────────────────────────────┤
│ Repository: django/django • Base commit: abc123def              │
│ Duration: 5.1 min • Cost: $0.18 • Steps: 12                    │
│                                                                │
│ Patch Generated                                                │
│ ┌────────────────────────────────────────────────────────────┐│
│ │ diff --git a/django/core/management/base.py               ││
│ │ --- a/django/core/management/base.py                       ││
│ │ +++ b/django/core/management/base.py                       ││
│ │ @@ -42,7 +42,7 @@ class BaseCommand:                       ││
│ │ -    def handle(self, *args, **options):                   ││
│ │ +    def handle(self, *args, **kwargs):                    ││
│ │          pass                                               ││
│ │ [Copy] [Download]                                          ││
│ └────────────────────────────────────────────────────────────┘│
│                                                                │
│ Test Results                                                   │
│ ┌────────────────────────────────────────────────────────────┐│
│ │ ❌ 2 tests failed, 10 passed                               ││
│ │                                                            ││
│ │ FAILED tests/test_management.py::test_handle_args         ││
│ │ FAILED tests/test_management.py::test_handle_kwargs       ││
│ │ [View Full Logs]                                          ││
│ └────────────────────────────────────────────────────────────┘│
│                                                                │
│ Execution Trace                                                │
│ ┌────────────────────────────────────────────────────────────┐│
│ │ 1. 💭 Thought (0.5s)                                       ││
│ │    "I need to find where the bug is located..."           ││
│ │                                                            ││
│ │ 2. 🔧 Action: search_file (1.2s, $0.02)                   ││
│ │    search_file "handle" base.py                           ││
│ │                                                            ││
│ │ 3. 👁️ Observation                                         ││
│ │    Found 3 occurrences in base.py:                        ││
│ │    - Line 42: def handle(self, *args, **options)          ││
│ │    - Line 58: self.handle(*args, **options)               ││
│ │    - Line 72: return handle()                             ││
│ │                                                            ││
│ │ 4. 💭 Thought (0.3s)                                       ││
│ │    "I should change **options to **kwargs for consistency"││
│ │                                                            ││
│ │ 5. 🔧 Action: edit_file (0.8s, $0.03)                     ││
│ │    edit 42:42 <new code>                                  ││
│ │                                                            ││
│ │ ... (7 more steps)                                         ││
│ │ [Expand All]                                               ││
│ └────────────────────────────────────────────────────────────┘│
└────────────────────────────────────────────────────────────────┘
```

---

## 7. Leaderboard

```
┌────────────────────────────────────────────────────────────────┐
│ 🏆 Leaderboard                                                 │
├────────────────────────────────────────────────────────────────┤
│ Dataset: [SWE-bench Lite ▼]  Filters: [All Agents ▼]          │
│                                                                │
│ ┌────┬─────────────────┬──────────┬────────┬─────────┬───────┐│
│ │Rank│ Agent           │ Model    │ Pass@1 │ Avg Cost│ Runs  ││
│ ├────┼─────────────────┼──────────┼────────┼─────────┼───────┤│
│ │ 🥇 │ Agent-GPT4o-v3  │ GPT-4o   │ 35.0%  │ $45.50  │  10   ││
│ │ 🥈 │ Agent-Claude-v2 │ Claude   │ 30.0%  │ $38.20  │   8   ││
│ │ 🥉 │ Agent-Llama-v1  │ Llama3   │ 18.0%  │ $0.00   │   5   ││
│ │ 4  │ My-Agent-v1     │ GPT-4o   │ 25.0%  │ $42.00  │   3   ││
│ └────┴─────────────────┴──────────┴────────┴─────────┴───────┘│
│                                                                │
│ [Export CSV] [Share Leaderboard]                               │
└────────────────────────────────────────────────────────────────┘
```

---

## Mobile Responsive (Dashboard)

```
┌──────────────────────┐
│ ☰ Agent Benchmark 🔍 │
├──────────────────────┤
│ Quick Stats          │
│ ┌──────────────────┐ │
│ │ 5 Models         │ │
│ │ 12 Agents        │ │
│ │ 48 Runs          │ │
│ │ 35% Avg Pass     │ │
│ └──────────────────┘ │
│                      │
│ Recent Runs          │
│ ┌──────────────────┐ │
│ │ Run #123         │ │
│ │ Running...       │ │
│ │ 150/300 (50%)    │ │
│ │ ████████░░░░     │ │
│ └──────────────────┘ │
│ ┌──────────────────┐ │
│ │ Run #122         │ │
│ │ Completed ✅     │ │
│ │ 30% pass rate    │ │
│ └──────────────────┘ │
│                      │
│ [+ New Run]          │
└──────────────────────┘
```

---

## Design Tokens

### Colors (Applied)
- Primary actions: `#3b82f6` (blue-600)
- Success: `#10b981` (green-500)
- Error: `#ef4444` (red-500)
- Warning: `#f59e0b` (orange-500)
- Background: `#f9fafb` (gray-50)
- Text: `#111827` (gray-900)

### Typography
- Headings: Inter, 600-700 weight
- Body: Inter, 400 weight
- Code: Fira Code, 400 weight

### Spacing
- Card padding: 24px
- Section margin: 32px
- Element gap: 16px

---

## Próximos Passos

1. [ ] Criar protótipo interativo (Figma)
2. [ ] Testar com usuários
3. [ ] Iterar baseado em feedback
4. [ ] Implementar em Astro + React
