# Phase 3: UI/UX Design, Visual Assets & Figma/Canvas Workflow

No application code is written until the visual identity, tokens, screens, assets, and motion behavior are designed and approved by the user.

---

## 1. Pre-Flight Skill Activation (Mandatory)

Before designing, `ui-designer` MUST inspect `.agent-bus/discovered-skills.json` and load any installed design/motion skills (such as `impeccable`, `frontend-design`, `motion-design-skill`, `web-app-development`, `canvas-design`, or `brand-guidelines`). Apply their anti-AI-slop rules:
- Reject generic default purple-indigo gradients, boxy uniform cards, and Inter-only bland typography.
- Establish a deliberate **Visual Thesis** (brand mood, color hierarchy in OKLCH/hex, expressive display + legible body typography pairing, signature layout rhythm, and 1 intentional aesthetic focal point).

---

## 2. Deliverables Required in Phase 3

### A. Design System & Motion Spec (`docs/DESIGN_SYSTEM.md`)
Using [templates/DESIGN_SYSTEM.template.md](../templates/DESIGN_SYSTEM.template.md), specify:
- Color system (Light & Dark semantic tokens, surface elevation, WCAG AA >= 4.5:1 text contrast).
- Typography scale (font pairing, fluid sizes, weights, line heights, tabular numerals for data).
- Spacing, grid, radius, and shadow/border grammar.
- **Motion Choreography Spec**:
  - Duration tokens (`instant: 100ms`, `fast: 180ms`, `normal: 280ms`, `slow: 450ms`).
  - Easing/Spring tokens (e.g., `ease-out-quart`, `spring-snappy: { stiffness: 420, damping: 32 }`, `spring-gentle`).
  - Interruptibility rules (e.g., drawers/modals must smoothly reverse if closed mid-animation).
  - Reduced-motion fallback (`prefers-reduced-motion: reduce` -> opacity/instant state changes).

### B. Figma Variables & Token Contract (`contracts/design-tokens.json`)
Generate a **W3C Design Tokens (DTCG) / Figma Tokens Studio** compatible JSON file so tokens can be imported straight into **Figma Variables** AND consumed directly by Tailwind CSS v4 `@theme` / CSS variables:

```json
{
  "color": {
    "bg": { "canvas": { "$value": "#0B0D12", "$type": "color" } },
    "surface": { "card": { "$value": "#131722", "$type": "color" } },
    "accent": { "primary": { "$value": "#FF6B35", "$type": "color" } }
  },
  "typography": {
    "fontDisplay": { "$value": "Plus Jakarta Sans", "$type": "fontFamily" },
    "fontBody": { "$value": "Inter", "$type": "fontFamily" }
  },
  "motion": {
    "durationFast": { "$value": "180ms", "$type": "duration" },
    "easeOut": { "$value": [0.22, 1, 0.36, 1], "$type": "cubicBezier" }
  }
}
```

### C. Figma / Canvas Prototype (`design/canvas.html` + Optional Figma MCP Sync)
Deliver a visual, interactive board the user can inspect immediately:
1. **If Figma MCP / Penpot MCP / Stitch MCP / Excalidraw MCP is available**:
   - Push frames, layout hierarchy, and token variables directly, or extract exact frame links into `docs/DESIGN_SYSTEM.md`.
2. **Always generate `design/canvas.html`** (self-contained interactive Figma-style Artboard Canvas):
   - Zoomable/pannable artboard layout showing:
     - **Board 1 — Style Guide**: Live color swatches with contrast ratios, typography specimens, button/input/badge/toast interactive states, and clickable **Motion Curve Preview** cards.
     - **Board 2 — Desktop Screens (1440px)**: Key user-journey screens (Landing/Dashboard, Primary Workflow, Detail/Modal, Empty/Error states).
     - **Board 3 — Mobile Screens (390px)**: Responsive mobile adaptations & navigation pattern.
   - In **Antigravity**: also copy or render `canvas.html` as a user-facing HTML artifact when previewing so the user can inspect it interactively without needing a localhost server.
   - Export key wireframes as clean SVG files in `design/figma-export/*.svg` so the user can drag-and-drop them straight into Figma frames alongside `contracts/design-tokens.json`!

### D. Visual Assets (`design/assets/`)
- Generate custom hero imagery, brand illustrations, or product mockups using:
  - Antigravity: `generate_image` tool -> copy final assets into `design/assets/` (and `public/images/` in Phase 4).
  - Hermes Agent: configured image-generation tool or clean bespoke SVG illustrations.
- Produce a crisp SVG brand logo mark (`design/assets/logo.svg`) and consistent icon set plan (e.g., `lucide-react` or `phosphor-icons`).

### E. Component Inventory Contract (`contracts/component-inventory.json`)
List every reusable UI component with `name`, `props`, `states` (`default`, `hover`, `focus`, `loading`, `empty`, `error`), `tokens_used`, and `motion_spec`. This allows `fe-engineer` to build pixel-accurate components without re-reading `PRD.md` or `SRS.md`.
