# QA Verification & Release Report: {{PROJECT_NAME}}

- **QA Round**: 1 / 2 | **Owner**: `qa-guardian` | **Release Verdict**: `GO` / `NO-GO`

## 1. Automated Gate Summary
| Check | Command | Result | Notes |
| :--- | :--- | :--- | :--- |
| Typecheck | `npm run typecheck` | PASS / FAIL | ... |
| Lint | `npm run lint` | PASS / FAIL | ... |
| Unit / API Tests | `npm test` | PASS / FAIL | X passed, Y failed |
| Production Build | `npm run build` | PASS / FAIL | ... |
| E2E / Browser QA | Playwright + Live Browser | PASS / FAIL | Desktop 1440px & Mobile 390px |

## 2. SRS Requirements Traceability Matrix
| Req ID | Description | Automated Test / Evidence | Status |
| :--- | :--- | :--- | :--- |
| `FR-001` | ... | `tests/e2e/...` | PASS / FAIL |
| `NFR-001` | Performance & Responsive | Browser check | PASS / FAIL |

## 3. Visual, Motion & Accessibility Audit
- **Design Parity vs `design/canvas.html`**: PASS / DRIFT
- **Console / Network Errors**: 0 errors
- **Animation Smoothness & `prefers-reduced-motion`**: PASS / ISSUE
- **WCAG AA Contrast & Keyboard Focus**: PASS / ISSUE

## 4. Defect Log (Line-Anchored Tickets)
| Ticket | Severity | Owner | SRS ID | File Anchor | Summary & Repro | Status |
| :--- | :--- | :--- | :--- | :--- | :--- | :--- |
| `BUG-001` | P1 | `fe-engineer` | `FR-001` | `src/components/Foo.tsx:L20-L55` | ... | Open / Fixed |

## 5. Release Decision & Remaining P2 Backlog
- Go/No-Go justification and non-blocking polish items.
