# Software Requirements Specification (SRS): {{PROJECT_NAME}}

- **Version**: 1.0 | **Owner**: `pm-analyst` | **Traceability Key**: `FR-xxx`, `NFR-xxx`

## 1. Functional Requirements (Traceable to QA)

| ID | Feature | User Story / System Behavior | Acceptance Criteria (`AC`) | Priority |
| :--- | :--- | :--- | :--- | :--- |
| `FR-001` | ... | When user does X, system shall Y | Given A, When B, Then C | Must |
| `FR-002` | ... | ... | ... | Must |

## 2. Non-Functional Requirements (`NFR`)

| ID | Category | Requirement | Verification Method |
| :--- | :--- | :--- | :--- |
| `NFR-001` | Performance | LCP <= 2.5s; API p95 <= 300ms | Lighthouse / Playwright trace |
| `NFR-002` | Accessibility | WCAG 2.1 AA contrast (>= 4.5:1), full keyboard nav, `prefers-reduced-motion` | Browser a11y audit |
| `NFR-003` | Security | Server-side auth checks, input validation, zero client secret leaks | Security review & API tests |
| `NFR-004` | Responsiveness | Clean layout on 390px mobile and 1440px desktop (zero horizontal overflow) | Browser viewport check |

## 3. Edge Cases & Error Handling
- Empty data states, duplicate submissions, expired sessions, network failures, rate limits.

## 4. External Integrations & Data Retention
- Third-party APIs, webhooks, PII handling, backup expectations.
