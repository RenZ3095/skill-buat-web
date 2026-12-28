# Project Agent Rules: {{PROJECT_NAME}}

This workspace follows the **App Studio Orchestrator** (`app-studio-orchestrator`) multi-agent delivery workflow for **Antigravity**, **Codex** and **Hermes Agent**.

## Non-Negotiable Rules (All Agents & Subagents)

1. **No Code Before Design Sign-Off**:
   For new products or changed UX, do not scaffold or write application source code until `docs/PRD.md`, `docs/SRS.md`, `docs/ARCHITECTURE.md`, `contracts/*`, and `design/canvas.html` have user approval.

2. **Zero-Reread Context Discipline**:
   - Before doing any work, generate your minimal targeted brief:
     ```bash
     python3 "{{AGENT_BUS_SCRIPT}}" brief <your-role-id>
     ```
   - Read **only** your brief, assigned `contracts/*`, and explicit `path:Lstart-Lend` anchors. Never re-read unrelated implementation files or previous long docs listed in `DO NOT Re-Read`.
   - Frontend (`fe-engineer`) reads `contracts/api-contract.yaml` & `contracts/design-tokens.json` — never backend implementation files.
   - Backend (`be-engineer`) reads `contracts/api-contract.yaml` & `contracts/db-schema.*` — never frontend UI files.

3. **Register & Handoff Protocol**:
   - Register every key new/updated file with a 1-line summary and exported symbols:
     ```bash
     python3 "{{AGENT_BUS_SCRIPT}}" register --path "<file>" --owner "<role>" --summary "<1-line>" --exports "<symbols>"
     ```
   - Emit compact handoffs (<= 400 words) via `agent_bus.py handoff` and contract/bug deltas via `agent_bus.py post`.

4. **Skill-First UI, Motion & Codebase Craft**:
   Check `.agent-bus/discovered-skills.json` before Phase 3/4 and activate relevant local UI, Motion/Animation, Codebase, and QA skills.

5. **Independent QA & Quota Guardrails**:
   - `qa-guardian` verifies against `docs/SRS.md` (`FR-xxx` / `NFR-xxx`) and `design/canvas.html`, posting line-anchored `QA_BUG` tickets instead of editing feature code directly.
   - Cap automated QA fix loops at **2 rounds** before escalating to the user.
   - Default to economical models (`medium` effort) per `references/model-routing.md`.

6. **Release controls**: For audit-only requests never mutate the workspace. Follow app-studio-orchestrator references/release-controls.md after QA. Record staging evidence and specific production approval before deploying. Verify live revision, smoke tests and telemetry or mark unverified. Never include credentials in handoffs.

7. **Bus v1.2**: For writable sessions use doctor and resume, track tasks and read references/bus-controls.md in the installed skill. Record approval evidence for each gate. Escalate after two QA retries. Never bypass blockers with init --force. If the generated bus path belongs to another machine, use the current installation's scripts/agent_bus.py.
