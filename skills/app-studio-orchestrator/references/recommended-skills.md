# Local Skill Discovery & Recommended GitHub Skills

A great application rarely comes from a single generic prompt—it comes from composing specialized, battle-tested skills for **UI Craft**, **Motion/Animation**, **Codebase Architecture**, and **QA/Debugging**.

---

## 1. Automatic Local Laptop Skill Discovery (Phase 0)

Always scan the user's machine and current repo FIRST so agents reuse skills already installed locally before suggesting external installs:

```bash
python3 <skill_dir>/scripts/discover_skills.py --project-dir . --save .agent-bus/discovered-skills.json
```

The scanner automatically inspects standard Antigravity, Hermes, and Agent Skills locations:
- Project-local: `./.agents/skills/`, `./.agent/skills/`, `./.hermes/skills/`, `./.claude/skills/`, `./.codex/skills/`
- Global laptop paths:
  - Antigravity: `~/.gemini/config/skills/`
  - Hermes Agent: `~/.hermes/skills/`
  - Cross-agent open standard: `~/.agents/skills/`, `~/.claude/skills/`, `~/.codex/skills/`

Each discovered skill is auto-tagged into categories (`ui-design`, `motion-animation`, `codebase-craft`, `qa-testing`, `product-planning`, `other`) so each specialist agent knows exactly which local skills to load!

---

## 2. Curated High-Impact GitHub Skills (Verified 2026)

If the local scan finds gaps in **UI Design**, **Animation/Motion**, or **Codebase Craft**, suggest the relevant picks below to the user. All follow the open `agentskills.io` `SKILL.md` standard and work across **Antigravity** and **Hermes Agent**.

### A. UI / UX, Design Systems & Anti-AI-Slop

| Skill / Repo | What It Upgrades | Best Phase / Role | Install / Reference |
| :--- | :--- | :--- | :--- |
| **`pbakaus/impeccable`** *(Hermes pack: `DevvGwardo/impeccable`)* | Eliminates generic "AI-slop" UI; enforces OKLCH palettes, modular typography, visual critique, polish, & design audits | Phase 3 (`ui-designer`) & Phase 4 (`fe-engineer`) | `npx skills add pbakaus/impeccable` or `hermes skills install DevvGwardo/impeccable` |
| **`anthropics/skills` (`frontend-design`)** | Intentional aesthetic planning, typography, user-centric microcopy, restraint & self-critique | Phase 3 & Phase 4 (`fe-engineer`) | `npx skills add anthropics/skills --skill frontend-design` |
| **`vercel-labs/agent-skills` (`web-design-guidelines`)** | Production web UI standards: focus visibility, forms, accessibility, layout rigor | Phase 4 (`fe-engineer`) & Phase 5 (`qa-guardian`) | `npx skills add vercel-labs/agent-skills --skill web-design-guidelines` |
| **`jakubkrehel/skills`** | Fine-grained UI craft: typography, color, layout, accessibility, & PR interface review | Phase 3 & Phase 5 (`qa-guardian`) | `https://github.com/jakubkrehel/skills` |
| **`MengTo/Skills`** | Awwwards-level visual polish, landing pages, & design-to-code motion aesthetics | Phase 3 (`ui-designer`) & Phase 4 (`fe-engineer`) | `https://github.com/mengto/skills` |
| **`web-app-development`** *(Antigravity built-in)* | Modern web scaffolding, styling, layout & responsive UI best practices | Phase 4 (`fe-engineer`) | Already built into Antigravity! |

### B. Animation, Motion & Micro-Interactions

| Skill / Repo | What It Upgrades | Best Phase / Role | Install / Reference |
| :--- | :--- | :--- | :--- |
| **`LottieFiles/motion-design-skill`** | Universal UI motion principles: timing, easing, choreography, & Disney animation principles adapted for UI | Phase 3 (`ui-designer`) & Phase 4 (`fe-engineer`) | `https://github.com/LottieFiles/motion-design-skill` |
| **`frankxai/awesome-motion-design-agent-skills`** | Curated catalog for **Motion (Framer Motion)**, **GSAP**, **Lottie**, **Rive**, **Remotion**, & Motion QA | Phase 4 (`fe-engineer`) & Phase 5 (`qa-guardian`) | `https://github.com/frankxai/awesome-motion-design-agent-skills` |
| **`romanticamaj/awesome-ui-motion-skills`** | Curated index for web animations, shaders, 3D web (Three.js/R3F), & interactive design systems | Phase 3 & Phase 4 (`fe-engineer`) | `https://github.com/romanticamaj/awesome-ui-motion-skills` |
| **Emil Kowalski's Motion Skills** (`animate` / `review-animations`) | Interruptible state transitions, spring physics, and motion timing audits (drawers, dialogs, tabs) | Phase 4 (`fe-engineer`) & Phase 5 (`qa-guardian`) | Search via `npx skills find animate` or `agentskills.io` |

### C. Codebase Architecture, React Craft, TDD & QA

| Skill / Repo | What It Upgrades | Best Phase / Role | Install / Reference |
| :--- | :--- | :--- | :--- |
| **`obra/superpowers`** | Full engineering discipline: brainstorming, TDD, systematic debugging, verification-before-completion, code review | Phase 2, 4 (`fe`/`be`), & Phase 5 (`qa-guardian`) | Antigravity: `agy plugin install https://github.com/obra/superpowers` / Hermes: `hermes skills install obra/superpowers` |
| **`vercel-labs/agent-skills` (`react-best-practices` & `composition-patterns`)** | High-performance React/Next.js patterns, waterfall elimination, compound components (no prop explosion) | Phase 4 (`fe-engineer`) | `npx skills add vercel-labs/agent-skills --skill react-best-practices --skill composition-patterns` |
| **`anthropics/skills` (`webapp-testing`)** | Automated web app testing & verification patterns | Phase 5 (`qa-guardian`) | `npx skills add anthropics/skills --skill webapp-testing` |
| **`ZeroPointRepo/awesome-hermes-skills`** | Curated production-tested Hermes Agent skills directory | All phases in Hermes | `https://github.com/ZeroPointRepo/awesome-hermes-skills` |

---

## 3. Dual-Platform Skill Installation Cheatsheet

To keep ONE shared skill library usable by **both Antigravity and Hermes** on your laptop:

1. **Project-level (Zero duplication — works automatically in BOTH!)**:
   Place skills inside `<your-project>/.agents/skills/<skill-name>/SKILL.md`.
   - Antigravity discovers `.agents/skills/` automatically.
   - Hermes Agent discovers `.agents/skills/` inside Git repos (run `hermes skills trust` once per repo).
2. **Global laptop-level (Symlink trick)**:
   Store your personal skills in `~/.agents/skills/` and symlink them into both runtimes:
   ```bash
   mkdir -p ~/.agents/skills ~/.gemini/config/skills ~/.hermes/skills
   ln -sfn ~/.agents/skills/app-studio-orchestrator ~/.gemini/config/skills/app-studio-orchestrator
   ln -sfn ~/.agents/skills/app-studio-orchestrator ~/.hermes/skills/app-studio-orchestrator
   ```
3. **Security Rule**: Always skim a community skill's `SKILL.md` and `scripts/` before trusting/running it—skills execute with your agent's tools.
