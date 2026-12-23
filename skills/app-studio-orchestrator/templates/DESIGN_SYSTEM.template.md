# Design System & Motion Spec: {{PROJECT_NAME}}

- **Version**: 1.0 | **Owner**: `ui-designer`
- **Token Contract (Figma Variables / W3C DTCG)**: `contracts/design-tokens.json`
- **Interactive Canvas Prototype**: `design/canvas.html`
- **Figma Export SVGs**: `design/figma-export/`
- **Visual Assets**: `design/assets/`

## 1. Visual Thesis & Brand Direction
- **Aesthetic Identity**: (e.g., Editorial Warm Minimalism / Precision Industrial Dark / Tactile Craft)
- **Anti-Slop Guardrail**: Specific cliches avoided and intentional signature visual detail.

## 2. Color System (Semantic Tokens)
| Token | Light | Dark | Contrast Check | Usage |
| :--- | :--- | :--- | :--- | :--- |
| `--bg-canvas` | `#...` | `#...` | Base | Page background |
| `--surface-card` | `#...` | `#...` | Elevation 1 | Cards, panels |
| `--text-primary` | `#...` | `#...` | >= 7:1 | Headings, body |
| `--accent-primary` | `#...` | `#...` | >= 4.5:1 | Primary CTAs |

## 3. Typography & Spacing Scale
- **Display Font**: ... | **Body Font**: ... | **Mono Font**: ...
- **Type Scale**: `display`, `h1`, `h2`, `h3`, `body`, `caption`, `tabular-nums` for metrics.
- **Spacing & Radius**: 4px base grid, container max-width, border radius tokens.

## 4. Motion & Micro-Interaction Choreography
| Interaction | Duration | Easing / Spring | Reduced-Motion Behavior |
| :--- | :--- | :--- | :--- |
| Button / Card hover | `150ms` | `cubic-bezier(0.22, 1, 0.36, 1)` | Instant color shift |
| Drawer / Modal enter & exit | `260ms` | Spring `{ stiffness: 400, damping: 32 }` (interruptible) | `120ms` opacity fade |
| Page / List stagger | `280ms` (`40ms` stagger) | `ease-out-quart`, `transform` + `opacity` only | Instant render |

## 5. Screen Inventory (Mapped to `design/canvas.html`)
1. Screen 1 — Desktop (1440px) & Mobile (390px)
2. Screen 2 — Empty / Loading / Error states
