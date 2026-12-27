# Zero-Reread Inter-Agent Communication Protocol

Traditional multi-agent setups waste **60-80% of tokens** because every new agent re-reads the entire codebase, long PRD/SRS documents, and previous agents' chatter. This protocol replaces full-file rereading with a **Blackboard + Contract + Delta Bus** pattern.

---

## 1. Directory Layout (`.agent-bus/` & `contracts/`)

Created automatically by `scripts/agent_bus.py init`:

```text
<project-root>/
├── .agent-bus/
│   ├── STATE.json               # Master manifest (< 1.5k tokens): phase, locked decisions, file registry
│   ├── discovered-skills.json   # Cached local laptop + repo skill inventory
│   ├── messages.jsonl           # Append-only delta bus (CONTRACT_CHANGE, QA_BUG, BLOCKER, INFO)
│   └── handoffs/
│       ├── 01-pm-to-architect.json
│       ├── 02-architect-to-design.json
│       ├── 03-design-to-fe.json
│       └── 04-build-to-qa.json
└── contracts/
    ├── api-contract.yaml        # Shared truth between Architect, BE, FE, QA
    ├── db-schema.sql            # (or schema.prisma / drizzle) Shared truth for data layer
    ├── design-tokens.json       # W3C DTCG / Figma Variables shared between Designer, FE, QA
    └── component-inventory.json # Component list, props, states, motion specs
```

---

## 2. The 5 Rules of Zero-Reread Communication

1. **Contracts Over Implementation**:
   - `fe-engineer` NEVER reads `src/server/*` — it reads `contracts/api-contract.yaml`.
   - `be-engineer` NEVER reads `src/components/*` — it reads `contracts/api-contract.yaml` and `contracts/db-schema.*`.
   - `qa-guardian` NEVER reads every implementation file — it reads `docs/SRS.md` requirement IDs, `contracts/*`, and inspects only failing files via exact `path:Lstart-Lend`.
2. **One-Line File Registry (`STATE.json`)**:
   - Whenever an agent creates or meaningfully edits a key file, it registers a 1-line summary + exported symbol list via `agent_bus.py register`.
   - Downstream agents see the map of the project in **~300 tokens** instead of running `find` + reading 20 files.
3. **Strict Handoff Size Cap (<= 500 tokens)**:
   - Every handoff packet contains ONLY:
     - `decisions`: Bullet list of locked decisions (do not re-debate).
     - `artifacts`: Exact paths created.
     - `anchors`: Specific line ranges (`docs/SRS.md:L45-L92`, `src/api/auth.ts:L18-L64`).
     - `skip`: Explicit list of files the next agent MUST NOT re-read.
4. **Line-Anchored Delta Messages (`messages.jsonl`)**:
   - Message types: `HANDOFF`, `CONTRACT_CHANGE`, `QA_BUG`, `BLOCKER`, `DECISION`.
   - Every `QA_BUG` or `CONTRACT_CHANGE` MUST include exact line anchors (`refs: ["src/components/Cart.tsx:L42-L68"]`) and expected vs actual behavior so the receiving agent opens ONLY that 30-line window.
5. **Warm Reuse Before Respawn**:
   - In Antigravity: message the existing idle role subagent via `send_message` with the delta ticket so its prompt cache stays hot.
   - In Hermes: pass the output of `agent_bus.py brief <role>` directly inside `delegate_task` context so the fresh subagent never needs exploratory file-reading turns.

---

## 3. CLI Cheatsheet (`scripts/agent_bus.py`)

```bash
# 1. Initialize workspace bus (Phase 0)
python3 <skill_dir>/scripts/agent_bus.py init --project "MyApp"

# 2. Update phase & lock a key decision
# Requires recorded Gate 1. See bus-controls.md.
python3 <skill_dir>/scripts/agent_bus.py phase --set "phase-2-architecture" --decision "Use Next.js App Router + Supabase + Tailwind v4 + Motion"

# 3. Register a key file & its exported symbols (prevents rereads!)
python3 <skill_dir>/scripts/agent_bus.py register \
  --path "contracts/api-contract.yaml" \
  --owner "architect" \
  --summary "REST OpenAPI 3.1 contract for Auth, Projects, Billing" \
  --exports "POST /auth/login, GET /projects, POST /projects"

# 4. Emit a compact phase handoff
python3 <skill_dir>/scripts/agent_bus.py handoff \
  --from "ui-designer" \
  --to "fe-engineer" \
  --summary "Approved dark editorial aesthetic; 12 components specced; spring easing tokens ready." \
  --artifacts "docs/DESIGN_SYSTEM.md,contracts/design-tokens.json,contracts/component-inventory.json,design/canvas.html" \
  --skip "docs/PRD.md,docs/SRS.md,contracts/db-schema.sql"

# 5. Post a surgical delta message (e.g., QA bug or Contract Change)
python3 <skill_dir>/scripts/agent_bus.py post \
  --from "qa-guardian" \
  --to "fe-engineer" \
  --type "QA_BUG" \
  --severity "P1" \
  --summary "FR-004: Checkout drawer traps focus on mobile 375px width" \
  --refs "src/components/CheckoutDrawer.tsx:L55-L89"

# 6. Generate minimal targeted context brief for a role (< 1.5k tokens)
python3 <skill_dir>/scripts/agent_bus.py brief fe-engineer

# 7. Check overall studio status & open blockers/bugs
python3 <skill_dir>/scripts/agent_bus.py status
```

---

## 4. What to Exclude from Git

Add `.agent-bus/messages.jsonl` or leave `.agent-bus/` git-ignored if you only want clean product docs committed, OR keep `docs/` + `contracts/` + `design/` committed as living project documentation. Never store credentials, tokens, or `.env` values inside `.agent-bus/`.
