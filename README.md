# skill-buat-web (`app-studio-orchestrator`)

Portable Agent Skill (standar terbuka [`agentskills.io`](https://agentskills.io)) untuk **Google Antigravity**, **Codex** dan **Hermes Agent** — merancang, mendesain, membangun, dan menguji web/aplikasi secara end-to-end dengan sistem multi-agent hemat kuota.

## Versi 1.2.0 • Antigravity dan Codex

Baru di 1.2.0 • [Panduan bus dan migrasi](skills/app-studio-orchestrator/references/bus-controls.md). Persetujuan Gate 1–4 terkait isi artefak, pemblokiran P0/P1, batas dua putaran QA, penguncian lokal, resume, progress berbasis task, doctor dan backup global. CLI hanya mencatat bukti yang diberikan operator. Gunakan provider untuk otorisasi produksi.

Dari root repo skill, gunakan Python 3.10+ dan folder aplikasi yang sudah ada.

```bash
python3 -m unittest discover -s tests -v
python3 skills/app-studio-orchestrator/scripts/install_project.py "$HOME/proyek/aplikasi"
```

Uji runtime opsional dengan `python3 tests/runtime_smoke.py --live` setelah login ke agy dan codex. Memakai kuota satu prompt per CLI, menguji pembacaan versi dan bukti Gate 4 dengan kode acak pada salinan sementara. Tidak menginstal secara global. PASS berarti CLI membaca referensi yang tepat, bukan sertifikasi deployment.

Installer menyalin satu skill ke `.agents/skills/app-studio-orchestrator` di proyek. Instalasi identik aman diulang. Jika berbeda, tinjau perubahan lalu tambahkan `--upgrade` untuk membuat cadangan di root proyek. Pindahkan cadangan keluar sebelum commit. Tidak perlu memasang Hermes. Untuk sesi remote sertakan direktori skill dalam checkout proyek. Buka sesi baru pada folder aplikasi.

Coba di Codex dengan `$app-studio-orchestrator` atau sebut nama skill di Antigravity. Gunakan prompt berikut.

> Gunakan app-studio-orchestrator dalam mode AUDIT. Tunjukkan path SKILL.md, delapan mode, dan bukti yang diperlukan pada Gate 5. Jangan ubah file atau jalankan deploy.

Pastikan jawaban menyebut staging lulus, izin eksplisit, SHA dan target. Bila skill tidak ditemukan, cek folder workspace dan duplikasi instalasi global. Jika Python atau browser tidak tersedia, laporkan tes yang belum dijalankan. Untuk masalah state, baca status dan brief sebelum mencoba init. Jangan gunakan --force untuk resume.

- [Panduan dari perancangan hingga operasi](skills/app-studio-orchestrator/references/delivery.md)
- [Prompt proyek, mode dan handoff](skills/app-studio-orchestrator/references/prompts.md)
- [Prosedur release, target hosting dan pemulihan](skills/app-studio-orchestrator/references/release-controls.md)
- [Template bukti](skills/app-studio-orchestrator/templates/RELEASE.template.md)

Perubahan sejak 1.0 mencakup delapan mode, instalasi proyek, fase 6 staging, fase 7 produksi dan fase 8 pemantauan. Perintah release mencatat bukti dan memeriksa urutan, SHA serta target. Eksekusi CI/CD dan pengecekan izin tetap dilakukan di provider. Jangan gunakan perintah pencatatan sebagai mekanisme otorisasi.

## Fitur Utama
- **Plan & Design First (No Code Before Design Sign-Off)**:
  1. **Phase 0**: Inisialisasi state bus + pemindaian otomatis skill lokal di laptop (`discover_skills.py`) & rekomendasi skill GitHub (UI, Motion/Animation, Codebase, QA).
  2. **Phase 1 (`pm-analyst`)**: Menyusun `PRD.md` & `SRS.md` dengan ID terukur (`FR-xxx`, `NFR-xxx`).
  3. **Phase 2 (`architect`)**: Memilih tech stack paling cocok lewat matriks keputusan + ADR, diagram Mermaid, `contracts/api-contract.yaml`, dan `contracts/db-schema.*`.
  4. **Phase 3 (`ui-designer`)**: Design System, Figma Variables (`contracts/design-tokens.json` W3C DTCG), wireframe SVG export, **interactive HTML Design Canvas** (`design/canvas.html`), aset visual, dan spesifikasi animasi/Motion.
  5. **Phase 4 (`fe-engineer` & `be-engineer`)**: Coding paralel berbasis kontrak + aktivasi skill UI/Motion/Codebase.
  6. **Phase 5 (`qa-guardian`)**: Audit QA 5 lapis (static checks, SRS traceability, Playwright/Browser visual desktop & mobile, motion/a11y, security) dengan batas maksimal 2 loop perbaikan.
- **Zero-Reread Communication Bus (`scripts/agent_bus.py`)**: Agen saling berkomunikasi lewat `.agent-bus/STATE.json`, handoff ringkas (`<= 500` token), kontrak, dan tiket bug berjangkar baris (`file:Lstart-Lend`) tanpa membaca ulang seluruh repositori. Saat `agent_bus.py init` dijalankan di proyek baru, file **`AGENTS.md`** dan **`GEMINI.md`** otomatis dibuat untuk mengunci aturan studio di Antigravity maupun Hermes.
- **2-Seat Hermes Persona Profiles (`SOUL.md`)**: `setup_hermes.py --setup-2seat-profiles` otomatis menyiapkan profil `builder` (Seat A — Orchestrator, Architect, FE, BE) dan `studio-qa` (Seat B — PM, UI Critic, QA Guardian) lengkap dengan `SOUL.md` masing-masing.
- **Quota-Longevity Model Routing**: Dirancang khusus untuk **Google One AI Pro (Antigravity)** + **ChatGPT Business 2 Seats (Hermes/Codex)**.

---

## Cara Pasang Cepat

### 1. Di Hermes Agent (Langsung dari GitHub)
```bash
hermes skills tap add RenZ3095/skill-buat-web
hermes skills install RenZ3095/skill-buat-web/app-studio-orchestrator
hermes skills list --source local
```

### 2. Pasang Sekaligus untuk Antigravity + Hermes (1 Sumber di Laptop)
```bash
git clone https://github.com/RenZ3095/skill-buat-web.git /tmp/skill-buat-web
python3 /tmp/skill-buat-web/skills/app-studio-orchestrator/scripts/setup_hermes.py \
  --install-plugins \
  --install-recommended-skills \
  --setup-2seat-profiles
```
*(Hapus `--setup-2seat-profiles` jika kamu hanya ingin memakai 1 profil Hermes.)*

### 3. Via `npx skills` (Open Agent Skills CLI)
```bash
npx skills add RenZ3095/skill-buat-web --skill app-studio-orchestrator
```

---

## Setup Akun & Routing Model Hemat Kuota di Hermes

1. **Login ChatGPT Business (Codex OAuth)**:
   ```bash
   # Jika memakai 2 profil terpisah (Seat A & Seat B):
   hermes -p builder auth add openai-codex
   hermes -p studio-qa auth add openai-codex

   # Atau jika memakai 1 profil default:
   hermes auth add openai-codex
   ```

2. **Atur Subagent Model Routing (`advanced-delegation`)**:
   ```bash
   hermes plugins install advanced-delegation
   hermes delegation config
   ```
   Gunakan 4 rute berikut:
   | Route | Model & Reasoning | Peran |
   | :--- | :--- | :--- |
   | `build` *(default)* | `openai-codex` · `gpt-6.2-sol` (`medium`) | `orchestrator`, `architect`, `fe-engineer`, `be-engineer` |
   | `visual-pm` | `openai-codex` · `gpt-6.1-terra` (`medium`) | `pm-analyst`, `ui-designer`, review visual |
   | `fast-qa` | `openai-codex` · `gpt-6-luna` (`low`) | `qa-guardian`, unit test, lint, ringkasan bus |
   | `deep` | `openai-codex` · `gpt-6.2-astra` (`high`) | Eskalasi khusus bug P0 / arsitektur kompleks |

---

## Prompt Siap Paste untuk Antigravity IDE (Otomatis Pasang ke Hermes)
Paste prompt ini di chat **Antigravity IDE** pada laptop kamu:

```text
Clone https://github.com/RenZ3095/skill-buat-web.git ke folder sementara, lalu jalankan:
python3 <folder-clone>/skills/app-studio-orchestrator/scripts/setup_hermes.py --install-plugins --install-recommended-skills --setup-2seat-profiles
Jangan menimpa auth.json, .env, atau config.yaml Hermes yang sudah ada. Setelah selesai, verifikasi dengan `hermes skills list --source local` dan `python3 ~/.agents/skills/app-studio-orchestrator/scripts/discover_skills.py`, lalu tampilkan langkah login OAuth (`hermes auth add openai-codex`) dan `hermes delegation config` untuk saya jalankan sendiri.
```

---

## Struktur Repositori
```text
skills/
└── app-studio-orchestrator/
    ├── SKILL.md
    ├── references/
    │   ├── bus-controls.md
    │   ├── delivery.md
    │   ├── prompts.md
    │   ├── release-controls.md
    │   ├── agent-roles.md
    │   ├── communication-protocol.md
    │   ├── design-and-canvas-workflow.md
    │   ├── model-routing.md
    │   ├── qa-protocol.md
    │   ├── recommended-skills.md
    │   └── tech-stack-matrix.md
    ├── templates/
    │   ├── AGENTS.template.md
    │   ├── ARCHITECTURE.template.md
    │   ├── DESIGN_SYSTEM.template.md
    │   ├── RELEASE.template.md
    │   ├── PRD.template.md
    │   ├── QA_REPORT.template.md
    │   ├── SRS.template.md
    │   └── hermes/
    │       ├── SOUL.builder.md
    │       └── SOUL.studio-qa.md
    └── scripts/
        ├── studio_controls.py
        ├── install_project.py
        ├── agent_bus.py
        ├── discover_skills.py
        └── setup_hermes.py
```
