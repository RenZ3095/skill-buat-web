# System Architecture & Tech Stack ADR: {{PROJECT_NAME}}

- **Version**: 1.0 | **Owner**: `architect`

## 1. Tech Stack Decision Matrix

| Criterion (Weight) | Option A: {{STACK_A}} | Option B: {{STACK_B}} | Rationale |
| :--- | :--- | :--- | :--- |
| Fit for SRS/NFR (30%) | /5 | /5 | ... |
| UI/Motion Ergonomics (20%) | /5 | /5 | ... |
| Dev Velocity & Type Safety (25%) | /5 | /5 | ... |
| Hosting Cost & Simplicity (25%) | /5 | /5 | ... |
| **Weighted Total** | **X.X** | **X.X** | **Selected: Option ...** |

### Final Stack Summary
- **Frontend & Styling**: ...
- **Motion / Animation**: ...
- **Backend & API**: ...
- **Database & ORM**: ...
- **Auth & Deployment**: ...
- **Testing & QA**: ...

## 2. System Architecture Diagram

```mermaid
flowchart LR
  Client["Web / Mobile Client"] --> API["API / Server Layer"]
  API --> Auth["Auth Provider"]
  API --> DB["Database"]
```

## 3. Core Sequence Flow (Primary Journey)

```mermaid
sequenceDiagram
  participant U as User
  participant FE as Frontend
  participant BE as Backend
  participant DB as Database
  U->>FE: Trigger Action
  FE->>BE: API Request (typed)
  BE->>DB: Persist / Query
  DB-->>BE: Result
  BE-->>FE: Typed JSON Response
```

## 4. Contract Pointers (Single Source of Truth)
- **API Contract**: `contracts/api-contract.yaml`
- **Database Schema**: `contracts/db-schema.sql` (or `schema.prisma`)

## 5. Repository Blueprint & Ownership Map
```text
src/
├── app/            # fe-engineer
├── components/     # fe-engineer
├── styles/         # fe-engineer
├── api/            # be-engineer
├── server/         # be-engineer
└── tests/e2e/      # qa-guardian
```
