# Quota-Longevity Model Routing Guide
## Optimized for Google One AI Pro + ChatGPT Business (2 Seats)

Running a 7-agent workflow naively with top flagship models on every step will burn a 5-hour quota bucket in under 30 minutes. This guide routes every role to the **cheapest model that still delivers senior-grade output**, stretching your subscriptions across full multi-day builds.

---

## 1. Understanding Your Quota Budgets

### A. Google One AI Pro (in Google Antigravity)
- **Reset Rhythm**: Rolling **5-hour window** + **weekly rate limit** (shared across frontier Gemini models).
- **Available Models & Relative Burn Rate**:
  1. **Gemini 4 Neon** (`Low / Medium / High / Extra`) — Flagship deep reasoning. **Highest burn**. Reserve strictly for gnarly architecture tradeoffs, security reviews, or stubborn bugs.
  2. **Gemini 4 Carbon** (`Low / Medium / High`) — Frontier balanced architect/coder. **Moderate-high burn**. Ideal for Orchestrator, Architecture ADR, and Design System direction.
  3. **Gemini 4 Helium** / **Gemini 4 Hydrogen** (`Low / Medium / High`) — High-mileage daily workhorses. **Low-moderate burn**. Hydrogen is Antigravity's own Orchestrator executor model.
  4. **Gemini 3.8 Flash** (`Fast`, `Low / Medium / High`) — Ultra-fast, ultra-economical. **Lowest burn**. Ideal for PRD/SRS drafting, file scanning, test generation, QA checklists, and the Browser subagent (`flash`).
  5. **Antigravity Orchestrator Mode** — Built-in hybrid: automatically uses a smart planner (Carbon/Neon) only for planning turns and executes tool loops on Hydrogen. **Huge quota saver** for single-window builds.
  6. *Third-party models (Claude Sonnet 5.5 / Opus 5.5)* — Available on paid Pro, but consume quota significantly faster. Avoid using Opus for routine coding or QA.

### B. ChatGPT Business — 2 Seats (in Hermes Agent via `openai-codex` OAuth / Codex CLI)
- **Reset Rhythm (Standard Seat)**: Rolling **5-hour window** + **weekly allowance**, shared across ChatGPT web, Work, and Codex per seat. Each seat has its own independent usage pool (2 seats = 2 separate buckets).
- **Available OpenAI Codex Models & Relative Burn Rate**:
  1. **GPT-6.2 Astra** (`gpt-6.2-astra`) — Heavy reasoning & hardest coding/architecture (~6-50 local messages / 5h on Standard). **Highest burn** — escalation only!
  2. **GPT-6.2 Sol** (`gpt-6.2-sol`) — Primary coding & agent workhorse (~17-180 local messages / 5h — roughly **3-4x more mileage** than Astra!).
  3. **GPT-6.1 Terra** (`gpt-6.1-terra`) — Fast multimodal choice for writing, visual UI/screenshot critique, and browser/computer use.
  4. **GPT-6 Luna** (`gpt-6-luna`) — High-mileage, ultra-economical model for repeatable tasks: unit tests, lint/typecheck fixes, QA checklist verification, and handoff indexing.

---

## 2. Recommended Hybrid Topology (Best Overall Longevity)

Split work across **Antigravity (Google AI Pro)** and **Hermes Agent (ChatGPT Business 2 Seats)** so you effectively run **3 independent 5-hour quota pools** without paying extra API overages:

| Pool | Platform & Plan | Best Assigned Phases / Roles | Default Models |
| :--- | :--- | :--- | :--- |
| **Pool 1** | **Antigravity** (Google One AI Pro) | Interactive Design Canvas, Visual Asset Gen (`generate_image`), Frontend + Motion polish, Browser Visual QA, Orchestrator sprints | **Carbon (Med)** for Plan/Design; **Hydrogen/Helium (Med)** for FE; **Gemini 3.8 Flash** for QA & Browser |
| **Pool 2** | **Hermes — Seat A** (ChatGPT Business) | System Architecture, Backend APIs, DB migrations, Refactoring, Heavy Coding | **GPT-6.2 Sol (Med)** daily; **GPT-6.2 Astra** only if stuck > 2 tries |
| **Pool 3** | **Hermes — Seat B** (ChatGPT Business) | PRD/SRS writing, UI Visual Critique, Automated E2E/QA Regression, Cron/Background Test Runs, Telegram/Discord reports | **GPT-6.1 Terra** (docs/visual review) + **GPT-6 Luna** (tests/QA checks/bus summaries) |

> **Important**: Keep Seat A and Seat B aligned with your workspace's seat assignment/usage policy (e.g., separate Hermes profiles or distinct roles/machines rather than bypassing per-user terms).

---

## 3. Exact Role-to-Model Assignment Table

| Phase | Agent Role | Antigravity Primary | Hermes / Codex Primary | Reasoning Effort | Escalation Model (Only When Stuck) |
| :--- | :--- | :--- | :--- | :--- | :--- |
| 0 | `orchestrator` | Gemini 4 Carbon / Orchestrator | Seat A: `gpt-6.2-sol` | `Medium` | Gemini 4 Neon (`Medium`) |
| 1 | `pm-analyst` | Gemini 4 Helium / 3.8 Flash | Seat B: `gpt-6.1-terra` | `Low` / `Medium` | Gemini 4 Carbon |
| 2 | `architect` | Gemini 4 Carbon | Seat A: `gpt-6.2-sol` | `Medium` (`High` for final ADR) | Gemini 4 Neon / `gpt-6.2-astra` |
| 3 | `ui-designer` | Gemini 4 Carbon + `generate_image` | Seat B: `gpt-6.1-terra` | `Medium` | Gemini 4 Neon (complex design systems) |
| 4 | `fe-engineer` | Gemini 4 Hydrogen / Helium | Seat A: `gpt-6.2-sol` | `Medium` | Gemini 4 Carbon / `gpt-6.2-astra` |
| 4 | `be-engineer` | Gemini 4 Hydrogen / Helium | Seat A: `gpt-6.2-sol` | `Medium` | Gemini 4 Carbon / `gpt-6.2-astra` |
| 5 | `qa-guardian` | Gemini 3.8 Flash + Browser (`flash`) | Seat B: `gpt-6-luna` + `gpt-6.1-terra` (visual) | `Low` (`Medium` for E2E debug) | `gpt-6.2-sol` / Gemini 4 Helium |

---

## 4. Seven Anti-Burn Guardrails (Saves 50-75% Quota)

1. **Never default to `High` or `Extra/xhigh` thinking**: `Medium` produces ~95% of the quality at 30-50% of the thinking-token cost. Use `High` ONLY for Phase 2 Architecture ADR or stubborn P0 bugs.
2. **Enforce Zero-Reread (`agent_bus.py`)**: Passing a 600-token structured brief instead of letting an agent read 15 files saves 30k-80k input tokens per subagent spawn.
3. **Keep Subagents Warm in Antigravity**: Reuse an idle `fe-engineer` or `be-engineer` via `send_message` for QA bug fixes instead of spawning a new subagent from cold context.
4. **Never Run `Neon` or `Astra` on Boilerplate**: Scaffolding, Tailwind styling tweaks, CRUD endpoints, i18n, unit tests, and lint fixes belong strictly to `Hydrogen`, `Helium`, `3.8 Flash`, `Sol`, or `Luna`.
5. **Run Local Commands Instead of Asking LLMs to Guess**: Let `tsc --noEmit`, `eslint`, `vitest`, and `playwright` find errors deterministically; feed ONLY the failing error lines (not 500 lines of logs) to the fixing agent.
6. **Cap QA Fix Loops at 2 Rounds**: If the same bug survives 2 automated fix rounds, stop burning tokens, escalate once to `Carbon`/`Astra` OR ask the user.
7. **Watch Your 5-Hour Gauges**:
   - Antigravity App: **Settings > Models & Usage** (or `/usage` in `agy` CLI). Turn **Enable AI credit overages = Off** if you want zero unexpected spend.
   - ChatGPT Business: **Settings > Usage** before kicking off a multi-agent sprint. When Pool 1 hits 75%, seamlessly shift Phase 4/5 execution to Pool 2/3 via `.agent-bus/STATE.json`!
