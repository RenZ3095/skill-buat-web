# Tech Stack Selection Matrix & ADR Guide

Never pick a tech stack out of habit. In Phase 2, `architect` MUST evaluate the project's actual constraints from `docs/SRS.md` against this decision matrix, score at least **2 viable options**, and record the final choice as an Architecture Decision Record (ADR) inside `docs/ARCHITECTURE.md`.

---

## 1. Decision Factors to Score (1-5 Scale)

Before selecting tools, extract these constraints from `docs/SRS.md`:
1. **SEO & First-Load Speed**: Public landing pages/marketplaces need SSR/SSG; internal dashboards do not.
2. **Interactivity & Motion Richness**: Heavy canvas/3D/editorial animations vs standard CRUD forms.
3. **Data Complexity & Realtime**: Relational transactions (Postgres) vs document/realtime sync (Firestore/Supabase Realtime/Convex) vs offline-first (SQLite/IndexedDB).
4. **Target Platforms**: Web only, PWA, iOS+Android mobile, or Desktop.
5. **Hosting Budget & Ops Overhead**: Zero-ops free/starter tier vs dedicated VPS/Docker vs Cloud Run.
6. **AI/LLM Integration**: Streaming responses, background workers, vector search (`pgvector`).

---

## 2. Proven Stack Archetypes (2026 Defaults)

| Archetype | Frontend & Styling | Motion / Animation | Backend & Data | Auth & Hosting | When to Pick |
| :--- | :--- | :--- | :--- | :--- | :--- |
| **A. Marketing / Editorial / Portfolio** | Astro or Next.js (Static/SSR) + Tailwind CSS v4 | **Motion** (`motion/react`) + **GSAP** (scroll choreography) + **Lottie** | Minimal / Headless CMS or Markdown/MDX | Vercel / Cloudflare Pages | SEO-critical, ultra-fast load, rich visual storytelling |
| **B. Fullstack SaaS / Web App** | **Next.js (App Router)** + TypeScript + Tailwind v4 + shadcn/ui (Radix/Base UI) | **Motion** (`motion/react`) + CSS View Transitions | Next.js Route Handlers / Server Actions or **Hono** + **Drizzle/Prisma** + **PostgreSQL (Supabase/Neon)** | Better Auth / Clerk / Supabase Auth + Vercel or Cloud Run | Balanced fullstack speed, strong TS types end-to-end, relational data |
| **C. High-Speed SPA / Interactive Dashboard / Tool** | **Vite + React 19** + TypeScript + TanStack Router & Query + Tailwind v4 + shadcn/ui | **Motion** (`motion/react`) + CSS keyframes | **Hono / Fastify / FastAPI** + PostgreSQL or SQLite/Turso | Better Auth / Firebase Auth + Cloud Run / Fly.io | No SSR needed, snappy client navigation, clean API separation |
| **D. Realtime Collaborative / AI-Native App** | Next.js or Vite+React + Tailwind v4 | **Motion** + Canvas/WebGL (Three.js/R3F if 3D) | **Convex** or **Supabase Realtime** or **Firebase Firestore** + Streaming API | Firebase Auth / Clerk + Cloud Run / Vercel | Live cursors, chat, multiplayer state, streaming AI agents |
| **E. Cross-Platform Mobile + Web** | **Expo (React Native)** + NativeWind (or Flutter if heavy custom canvas) | **Reanimated** + **Lottie** / **Rive** | Hono / FastAPI / Supabase / Firebase | Supabase Auth / Firebase Auth + EAS / Cloud Run | App Store / Play Store requirement alongside web |
| **F. Data/ML/Python-Heavy App** | Next.js or Vite+React + Tailwind v4 | **Motion** + ECharts / Recharts / D3 | **FastAPI (Python 3.12)** + Pydantic + SQLAlchemy + Postgres (`pgvector`) | JWT / Better Auth + Docker / Cloud Run | Heavy Python ML, scraping, pandas, or agent pipelines |

---

## 3. Anti-Patterns to Reject

- **Over-engineering MVP**: Do NOT add Kafka, Kubernetes, GraphQL federation, or microservices unless `NFR` explicitly proves multi-team scale.
- **Unstyled/Fragile Animation**: Do NOT mix 3 competing animation libraries unless justified (e.g., use `Motion` for UI transitions + `GSAP` only if complex scroll pinning is required; always support `prefers-reduced-motion`).
- **Loose Untyped Contracts**: Always enforce end-to-end schema validation (`Zod` in TS, `Pydantic` in Python) derived from `contracts/api-contract.yaml`.

---

## 4. Contract Deliverables Required Before Leaving Phase 2

`architect` MUST output all three files and register them via `agent_bus.py register`:
1. `docs/ARCHITECTURE.md` — Stack decision table, ADR rationale, Mermaid system architecture + auth/data sequence diagram, and directory blueprint.
2. `contracts/api-contract.yaml` — Every endpoint/RPC with request/response schemas, error codes, and auth requirements.
3. `contracts/db-schema.sql` (or `contracts/schema.prisma` / `contracts/schema.ts`) — Entities, foreign keys, indexes, and access policies.
