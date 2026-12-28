# skill-buat-web (`app-studio-orchestrator`)

Portable Agent Skill (standar terbuka [`agentskills.io`](https://agentskills.io)) untuk **Google Antigravity**, **Codex** dan **Hermes Agent** — merancang, mendesain, membangun, dan menguji web/aplikasi secara end-to-end dengan sistem multi-agent hemat kuota.

## Versi 1.2.0 • Antigravity dan Codex

Baru di 1.2.0 • [Panduan bus dan migrasi](skills/app-studio-orchestrator/references/bus-controls.md). Persetujuan Gate 1–4 terkait isi artefak, pemblokiran P0/P1, batas dua putaran QA, penguncian lokal, resume, progress berbasis task, doctor dan backup global. CLI hanya mencatat bukti yang diberikan operator. Gunakan provider untuk otorisasi produksi.

Dari root repo skill, gunakan Python 3.10+ dan folder aplikasi yang sudah ada.

```bash
python3 -m unittest discover -s tests -v
python3 skills/app-studio-orchestrator/scripts/install_project.py "$HOME/proyek/aplikasi"
```

Uji runtime opsional dengan `python3 tests/runtime_smoke.py --live` setelah login ke `agy` dan `codex`. Memakai kuota satu prompt per CLI, memakai probe ID acak 8 karakter hex (`secrets.token_hex(4)`), memvalidasi output JSON secara *exact match* (tanpa *partial match*) terhadap `metadata.version` di `SKILL.md`, `QA_REPORT.md`, dan probe ID pada salinan sementara, serta memisahkan status `BLOCKED` (CLI tidak ada, timeout, auth error, runtime error) dan `FAIL` (parsing error, validation failure) dengan diagnostik tersanitasi. Tidak menginstal secara global. PASS berarti CLI membaca referensi yang tepat, bukan sertifikasi deployment.

## Kompatibilitas Versi

| Komponen | Dukungan | Catatan |
| :--- | :--- | :--- |
| Python | 3.10+ | Hanya memakai Python standard library |
| Google Antigravity (`agy` / IDE) | Didukung | Global via `~/.gemini/config/skills/` (symlink ke `~/.agents/skills/`) |
| OpenAI Codex CLI | Didukung | Memindai `~/.agents/skills/` secara native (jangan duplikasi ke `~/.codex/skills/`) |
| Hermes Agent | Didukung (opsional) | Global via `~/.hermes/skills/` (symlink ke `~/.agents/skills/`) |
| `STATE.json` v1.0 / v1.1 | Kompatibel | Tetap terbaca tanpa `init --force`; field lama dipertahankan |

Lihat [CHANGELOG.md](CHANGELOG.md) untuk rincian perubahan per versi.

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

### 2. Pasang Global untuk Antigravity + Codex + Hermes (1 Sumber di Laptop)
```bash
git clone https://github.com/RenZ3095/skill-buat-web.git "$HOME/Developer/skills/skill-buat-web"
python3 "$HOME/Developer/skills/skill-buat-web/skills/app-studio-orchestrator/scripts/setup_hermes.py"
```
Skrip menyimpan satu salinan kanonik di `~/.agents/skills/app-studio-orchestrator` (otomatis terbaca oleh Codex secara native tanpa duplikasi di `~/.codex/skills/`), lalu membuat symlink ke `~/.gemini/config/skills/` (Antigravity) dan `~/.hermes/skills/` (Hermes jika tersedia). Tambahkan opsi berikut hanya bila Anda juga memakai profil Hermes 2-seat atau plugin tambahan:
```bash
python3 "$HOME/Developer/skills/skill-buat-web/skills/app-studio-orchestrator/scripts/setup_hermes.py" \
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

## Contoh Penggunaan Bus v1.2

```bash
SKILL="$HOME/.agents/skills/app-studio-orchestrator"
studio_bus() { python3 "$SKILL/scripts/agent_bus.py" "$@"; }

# 1. Periksa dependensi & inisialisasi / resume proyek
studio_bus doctor
studio_bus init --project "AplikasiSaya"

# 2. Catat task & progress (status done wajib --evidence)
studio_bus task FR-01 doing --title "Alur login"
studio_bus task FR-01 done --evidence "tests/login.spec.ts"
studio_bus progress

# 3. Persetujuan Gate 1–4 berbasis artefak nyata (tunggu keputusan user dulu)
studio_bus phase --set phase-1-product
studio_bus gate 1 --by "owner" --evidence "review-gate-1" --file docs/PRD.md --file docs/SRS.md

# 4. Handoff & brief ringkas antaragen (zero-reread)
studio_bus handoff --from pm-analyst --to architect --summary "PRD/SRS disetujui" --artifacts docs/PRD.md,docs/SRS.md
studio_bus brief architect
studio_bus resume
```

## Panduan Upgrade

1. Tarik update terbaru pada clone repository Anda:
   ```bash
   git fetch --all --prune
   git checkout main   # atau branch fitur yang ingin diuji
   git pull --ff-only
   ```
2. Jalankan seluruh automated test sebelum memasang:
   ```bash
   python3 -m unittest discover -s tests -v
   ```
3. Perbarui instalasi **global** (backup otomatis disimpan ke `<config>/studio-backups/v-*/app-studio-orchestrator` di luar direktori discovery):
   ```bash
   python3 skills/app-studio-orchestrator/scripts/setup_hermes.py
   ```
   Untuk instalasi **proyek-lokal**, gunakan:
   ```bash
   python3 skills/app-studio-orchestrator/scripts/install_project.py "$HOME/proyek/aplikasi" --upgrade
   ```
   *(Pindahkan folder `.studio-backup-*` keluar dari root proyek sebelum commit.)*
4. Buka sesi chat baru atau reload IDE agar ringkasan deskripsi skill di awal sesi diperbarui.

## Troubleshooting

- **Skill muncul ganda di Codex**: Codex membaca `~/.codex/skills` dan `~/.agents/skills` sekaligus. Simpan sumber utama hanya di `~/.agents/skills/app-studio-orchestrator` dan hapus duplikat di `~/.codex/skills/app-studio-orchestrator` jika ada.
- **`Gate N stale: <file>`**: Isi artefak berubah setelah persetujuan. Tinjau ulang perubahan lalu jalankan ulang `gate N` (dan `gate 4` bila perlu).
- **`Open P0/P1: MSG-xxxx`**: Selesaikan tiket `QA_BUG`/`BLOCKER` berprioritas `P0`/`P1` via `agent_bus.py resolve`, lalu ulangi `gate 4` bila Gate 4 ikut dibatalkan.
- **`QA retry limit reached: escalate to user`**: Dua putaran perbaikan (`phase-5` → `phase-4`) sudah terpakai. Eskalasikan ke user, lalu jalankan `agent_bus.py qa-reset --by "<owner>" --evidence "<rujukan>"`.
- **Gagal di `tests/runtime_smoke.py --live`**:
  - `BLOCKED: CLI not found` — pastikan `agy`/`codex` ada di `PATH`.
  - `BLOCKED: auth error` — periksa login CLI (`codex login status` atau login `agy`).
  - `BLOCKED: timeout` — jaringan lambat atau CLI menunggu prompt interaktif.
  - `FAIL: parsing error` — output model bukan objek JSON valid dengan key `version`, `gate4_report`, `probe_id`.
  - `FAIL: validation failure` — nilai `version`, `gate4_report`, atau `probe_id` tidak sama persis (*exact match*).
- **Sesi IDE lama masih menampilkan versi lama**: Mulai percakapan baru atau reload jendela Antigravity/Codex agar metadata skill terbaru dimuat.

## Struktur Repositori
```text
CHANGELOG.md
README.md
tests/
├── runtime_smoke.py
├── test_runtime_smoke.py
└── test_studio.py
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
