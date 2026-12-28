# Agent Roles & Dual-Platform Invocation Guide

Each agent owns a strictly scoped slice of the project. No agent performs another agent's job, and no agent reads files outside its assigned contract and handoff brief.

---

## 1. Roster & Ownership Boundaries

| Role ID | Title | Owns (Write Access) | Reads Only (Zero-Reread) | Never Touches |
| :--- | :--- | :--- | :--- | :--- |
| `orchestrator` | Tech Lead & Gatekeeper | `.agent-bus/STATE.json`, phase gates, integration checks | `STATE.json`, handoff summaries (`<= 500 tokens`), build exit codes | Bulk app implementation code |
| `pm-analyst` | Product & Requirements Analyst | `docs/PRD.md`, `docs/SRS.md` | User brief, `STATE.json` | Code, DB schemas, UI CSS |
| `architect` | System & Stack Architect | `docs/ARCHITECTURE.md`, `contracts/api-contract.yaml`, `contracts/db-schema.*` | `agent_bus.py brief architect`, `docs/SRS.md` (FR/NFR tables) | App UI code, visual assets |
| `ui-designer` | UI/UX, Assets & Motion Designer | `docs/DESIGN_SYSTEM.md`, `contracts/design-tokens.json`, `contracts/component-inventory.json`, `design/canvas.html`, `design/assets/*` | `agent_bus.py brief ui-designer`, `docs/PRD.md` (personas/flows only), `discovered-skills.json` | Backend code, DB migrations |
| `fe-engineer` | Frontend & Motion Engineer | `src/app/*`, `src/components/*`, `src/styles/*`, frontend tests | `agent_bus.py brief fe-engineer`, `contracts/design-tokens.json`, `contracts/component-inventory.json`, `contracts/api-contract.yaml` | Backend routes, DB migrations, PRD/SRS full text |
| `be-engineer` | Backend & Data Engineer | `src/api/*`, `src/server/*`, `db/*`, backend tests | `agent_bus.py brief be-engineer`, `contracts/api-contract.yaml`, `contracts/db-schema.*` | Frontend components, CSS, canvas HTML |
| `qa-guardian` | QA & Release Guardian | `tests/e2e/*`, `docs/QA_REPORT.md`, `QA_BUG` bus tickets | `agent_bus.py brief qa-guardian`, `docs/SRS.md` (`FR`/`NFR` IDs), `contracts/api-contract.yaml`, `design/canvas.html` | Direct feature edits (posts bug tickets instead) |

---

## 2. Standard Subagent Prompt Template (Copy-Paste Ready)

Whenever the Orchestrator spawns ANY specialist agent (in Antigravity or Hermes), pass this exact compact prompt structure:

```text
Role: <role-id> (<Role Title>)
Mission: <1-2 sentence concrete objective for this phase>

STRICT CONTEXT RULES (Zero-Reread):
1. Run: `python3 <skill_dir>/scripts/agent_bus.py brief <role-id>` and read ONLY its output plus the listed contract files.
2. Do NOT scan or read unrelated repository files or earlier long docs.
3. Activate matching skills from `.agent-bus/discovered-skills.json` for your domain before writing code/design.

Assigned Inputs:
- <exact file path or file:Lstart-Lend>

Required Deliverables:
- <exact output file path(s)>

Completion Protocol:
1. Verify your outputs (lint/schema/build/test check).
2. Register every new/modified key file:
   `python3 <skill_dir>/scripts/agent_bus.py register --path <file> --owner <role-id> --summary "<1-line summary>" --exports "<key symbols>"`
3. Emit a compact handoff (<= 400 words):
   `python3 <skill_dir>/scripts/agent_bus.py handoff --from <role-id> --to <next-role> --summary "<decisions & key anchors>" --artifacts "<comma-separated paths>" --skip "<files next agent must NOT reread>"`
```

---

## 3. Running in Antigravity

Antigravity supports three orchestration patterns depending on project size:

### Pattern A: `invoke_subagent` + `send_message` (Recommended Default — Most Quota-Friendly)
- **Orchestrator** is your main conversation (using **Gemini 4 Carbon** or **Orchestrator** mode).
- Use `define_subagent` once per session to register lightweight role definitions (`pm-analyst`, `architect`, `ui-designer`, `fe-engineer`, `be-engineer`, `qa-guardian`) with `enable_write_tools: true`.
- Launch independent phases in parallel (e.g., `fe-engineer` and `be-engineer` simultaneously in Phase 4) via a single `invoke_subagent` call.
- For **UI/Visual QA in Phase 5**, delegate live browser testing to Antigravity's built-in **`browser` subagent** with `Model: "flash"` (when available, otherwise use the host browser or Playwright).
- For follow-up bug fixes, reuse an existing idle subagent via `send_message` with a delta bug ticket (`file:Lstart-Lend`) rather than spawning a brand-new subagent—this preserves warm prompt cache and avoids re-reading!

### Pattern B: `/swarm` (For Large Multi-Module Apps — Only When User Invokes `/swarm`)
- If the user explicitly runs `/swarm`, map each role to a swarm worker (`pm`, `arch`, `design`, `fe`, `be`, `qa`) using the shared board for `@mentions` of delta messages while `.agent-bus/STATE.json` remains the compact source of truth.

### Pattern C: `/plan` + `/grill-me` (Interactive Discovery)
- For complex greenfield products, recommend the user start Phase 0/1 with `/grill-me` (to resolve edge cases fast) or `/plan` before launching Phase 4 coding.

---

## 4. Running in Hermes Agent

Hermes Agent supports two clean multi-agent topologies:

### Topology A: Single Coordinator + `delegate_task` Subagents (Fastest Setup)
- Hermes's `delegate_task` spawns isolated subagents with fresh context windows (great for preventing context bloat!).
- Because isolated subagents cannot see sibling memory directly, `.agent-bus/` acts as the **shared project blackboard**:
  1. Coordinator runs `agent_bus.py init`.
  2. Coordinator calls `delegate_task` for `pm-analyst` -> writes `PRD.md` + `SRS.md` + runs `agent_bus.py handoff`.
  3. Coordinator calls `delegate_task` in parallel for `fe-engineer` and `be-engineer`, instructing each to run `agent_bus.py brief <role>`.
  4. Coordinator calls `delegate_task` for `qa-guardian` -> runs tests + browser checks -> writes `QA_REPORT.md` + posts `QA_BUG` deltas.

### Topology B: Multi-Profile Hermes Fleet (`advanced-delegation` plugin + 2 ChatGPT Business Seats)
- Create two lightweight Hermes profiles mapped to your two ChatGPT Business seats:
  - Profile `builder` (Seat A — `GPT-6.2 Sol`, escalate `GPT-6.2 Astra`): handles `orchestrator`, `architect`, `fe-engineer`, `be-engineer`.
  - Profile `studio-qa` (Seat B — `GPT-6.1 Terra` + `GPT-6 Luna`): handles `pm-analyst`, `ui-designer`, `qa-guardian`, visual reviews, and scheduled regression runs.
- Both profiles point at the same workspace folder and synchronize exclusively through `.agent-bus/` (`STATE.json`, `handoffs/`, `messages.jsonl`) and `contracts/`.
- Remember to trust workspace skills in Hermes: `hermes skills trust` (or place this skill in `~/.hermes/skills/app-studio-orchestrator/`).
