# Phase 5: Dedicated QA Guardian Protocol

`qa-guardian` is an independent quality gatekeeper. It NEVER writes feature code directly—it verifies the built application against `docs/SRS.md`, `contracts/*`, and `design/canvas.html`, then posts surgical, line-anchored bug tickets when defects are found.

---

## 1. QA Inputs (Zero-Reread)

`qa-guardian` loads ONLY:
1. `python3 <skill_dir>/scripts/agent_bus.py brief qa-guardian`
2. `docs/SRS.md` (specifically the `FR-xxx`, `NFR-xxx`, and Acceptance Criteria tables)
3. `contracts/api-contract.yaml` & `contracts/design-tokens.json`
4. `design/canvas.html` (visual reference baseline)

---

## 2. Five-Layer Verification Checklist

### Layer 1: Static & Build Integrity (Deterministic First — Zero LLM Guesswork)
Run commands directly and capture ONLY failing outputs:
- Typecheck (`tsc --noEmit` / `mypy` / `pyright`)
- Linter & formatting (`eslint` / `biome` / `ruff`)
- Production build (`npm run build` / `vite build`)

### Layer 2: Functional & API Contract Verification (SRS Traceability)
- Run unit & integration test suites (`vitest` / `jest` / `pytest`).
- Verify every `FR-xxx` ID in `docs/SRS.md` has at least one passing automated test or recorded verification step.
- Verify API responses, status codes, validation errors (400/401/403/404/422), and edge cases (empty state, invalid input, duplicate submission) match `contracts/api-contract.yaml`.

### Layer 3: Live Browser & E2E Testing (Playwright + Visual Inspection)
- Start the app server cleanly (`IsDaemon: true` in Antigravity, or background process in Hermes).
- Execute Playwright E2E flows for critical user journeys (happy path + negative/edge path).
- Perform live browser visual inspection:
  - **Codex**: Use an available browser or Playwright. Record missing runtime as untested.
  - **Antigravity**: Delegate to the built-in **`browser` subagent** with `Model: "flash"`.
  - **Hermes Agent**: Use Hermes's built-in browser tool + screenshot vision analysis (Seat B `GPT-6.1 Terra`).
- Verify across viewports:
  - Desktop (`1440x900`) and Mobile (`390x844`): zero horizontal overflow, readable hierarchy, properly aligned elements.
  - Zero console errors, zero uncaught page exceptions, zero broken images (`naturalWidth > 0`), zero failed 4xx/5xx API requests on initial load.

### Layer 4: Visual Fidelity, Motion & Accessibility Audit
- **Design Parity**: Compare live UI against `design/canvas.html` and `contracts/design-tokens.json` (fonts loaded, colors accurate, dark/light mode intact).
- **Motion & Animation QA**:
  - Interactions feel snappy (no sluggish > 500ms blocking transitions).
  - Interrupting a drawer/modal/menu mid-animation does not glitch or lock scroll.
  - `prefers-reduced-motion: reduce` degrades gracefully without breaking visibility.
  - No layout shift (CLS) during entry animations (animate `transform`/`opacity`, never `width`/`height`/`top`/`left` unless FLIP/layout-projected).
- **Accessibility**: Keyboard tab order, visible `:focus-visible` rings, semantic landmarks, form `<label>` bindings, alt text, and contrast >= 4.5:1.

### Layer 5: Security & Performance Hygiene
- No secrets/API keys exposed in client bundles or `.env` tracked in Git.
- Auth guards verified on protected routes & server endpoints (not client-only redirects).
- Reasonable bundle size, optimized images (`loading="lazy"` below fold), no N+1 query loops.

---

## 3. Severity Classification & Bounded Fix Loop

| Severity | Definition | Release Impact |
| :--- | :--- | :--- |
| **P0 (Blocker)** | App crashes, build fails, auth bypass, data loss, core `FR-xxx` broken | **NO-GO** — Must fix immediately |
| **P1 (Major)** | Broken mobile layout, API mismatch, console errors, broken animation/focus trap | **NO-GO** — Must fix before release |
| **P2 (Minor)** | Slight spacing drift, micro-copy polish, nice-to-have refactor | **GO with Backlog** — Document in `QA_REPORT.md` |

### Surgical Bug Ticket Protocol (Zero-Reread Fix Loop)
For each `P0` / `P1` issue, `qa-guardian` posts a compact ticket via `agent_bus.py post`:
```bash
python3 <skill_dir>/scripts/agent_bus.py post \
  --from "qa-guardian" \
  --to "fe-engineer" \
  --type "QA_BUG" \
  --severity "P1" \
  --summary "FR-003: Submit button stays disabled after validation error is corrected" \
  --refs "src/components/SignupForm.tsx:L62-L98"
```

- **Max 2 Automated Fix Rounds**:
  - Round 1: Engineers fix all P0/P1 tickets using ONLY the referenced `file:Lstart-Lend` -> QA re-runs affected checks.
  - Round 2: Final cleanup pass for any regression.
  - If P0/P1 remains after Round 2: **STOP** to protect quota, write the exact root-cause findings into `docs/QA_REPORT.md`, and escalate to the user with options.
