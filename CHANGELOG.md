# Changelog

Seluruh perubahan penting pada `skill-buat-web` (`app-studio-orchestrator`) dicatat berdasarkan riwayat commit aktual.

## [1.2.0] - 2026-12-28

### Ditambahkan
- **Gate 1–4 approval evidence & artifact hashing** (`scripts/studio_controls.py`, `scripts/agent_bus.py`):
  - Perpindahan fase wajib satu langkah (`phase-0` hingga `phase-5`) dengan persetujuan Gate 1–3 tercatat sebelum maju.
  - Gate 4 wajib dijalankan di `phase-5`, menyertakan `--file docs/QA_REPORT.md` tidak kosong, dan terikat full 40-hex commit `--sha`.
  - Perubahan isi artefak yang sudah disetujui langsung terdeteksi via SHA-256 (`Gate N stale`) dan memblokir transisi fase maupun rilis.
- **Pemblokiran QA_BUG & BLOCKER P0/P1**:
  - Tiket `QA_BUG` atau `BLOCKER` berstatus terbuka dengan severity `P0`/`P1` memblokir Gate 4 dan promosi rilis.
  - Tiket kritis baru otomatis membatalkan Gate 4 dari `STATE.json` sehingga wajib verifikasi dan persetujuan ulang.
- **Batas maksimal 2 putaran QA retry**:
  - Pengembalian dari fase 5 ke fase 4 atau lebih awal menambah `qa_rounds`; putaran ke-3 diblokir hingga eskalasi disetujui lewat `qa-reset --by ... --evidence ...`.
  - Verifikasi produksi sukses (`release verify`) mereset `qa_rounds` ke `0`.
- **OS locking & atomic file writes**:
  - Penguncian eksklusif lintas proses (`fcntl.flock` di Unix / `msvcrt.locking` di Windows) serta penulisan atomik (`mkstemp` + `fsync` + `os.replace`) untuk `STATE.json` dan `messages.jsonl`.
- **Automatic session resume, task progress, & dependency doctor**:
  - `init` ulang tanpa `--force` otomatis menampilkan laporan `resume`.
  - Subcommand `task`, `progress`, dan `resume` melacak rasio penyelesaian task berbasis `--evidence` wajib saat status `done`.
  - Subcommand `doctor` memeriksa Python 3.10+, `git`, `node` & package manager dari `package.json`/lockfile, serta runtime opsional (`agy`, `antigravity`, `codex`, `hermes`).
- **Automatic global backup pada `setup_hermes.py`**:
  - Menyimpan instalasi lama ke `<config>/studio-backups/v-*/app-studio-orchestrator` di luar direktori discovery sebelum mengganti instalasi.
- **Dokumentasi & panduan bus v1.2**:
  - `references/bus-controls.md`, pembaruan `SKILL.md`, `references/communication-protocol.md`, `references/release-controls.md`, dan `templates/AGENTS.template.md`.
- **Live runtime smoke test & regression test harness**:
  - `tests/runtime_smoke.py` memakai probe ID ringkas (`secrets.token_hex(4)`), output JSON terstruktur dengan *exact matching* (tanpa *partial match*), pembacaan versi langsung dari frontmatter `SKILL.md`, sanitasi diagnostik dari pola rahasia, dan klasifikasi jelas (`PASS`, `BLOCKED: CLI not found`, `BLOCKED: timeout`, `BLOCKED: auth error`, `BLOCKED: runtime error`, `FAIL: parsing error`, `FAIL: validation failure`).
  - `tests/test_runtime_smoke.py` menambahkan 6 regression test deterministik tanpa memanggil model live.

### Diubah
- `README.md` dilengkapi panduan instalasi global tanpa duplikasi Codex, contoh penggunaan bus v1.2, matriks kompatibilitas versi, panduan upgrade, dan troubleshooting.
- `tests/test_studio.py` diperluas menjadi 22 unit test untuk seluruh guard, lock paralel, backup global, retry QA, doctor, dan progres task.

## [1.1.0] - 2026-12-27

### Ditambahkan
- Delapan mode eksekusi: `GREENFIELD`, `EXISTING`, `AUDIT`, `MVP`, `DESIGN_ONLY`, `MAINTENANCE`, `DEPLOY_ONLY`, dan `PRODUCTION`.
- Pipeline 9 fase dengan tambahan Phase 6 (kandidat rilis & staging), Phase 7 (produksi), dan Phase 8 (verifikasi & pemulihan).
- `scripts/install_project.py` untuk instalasi proyek-lokal yang aman, idempoten, dan mendukung `--upgrade` dengan backup `.studio-backup-*`.
- Perintah `agent_bus.py release` (`candidate`, `stage-pass`, `stage-fail`, `approve`, `deploy`, `verify`, `incident`, `rollback`, `abort`) dengan validasi transisi, SHA 40-hex, dan target.
- Referensi `delivery.md`, `prompts.md`, `release-controls.md`, dan template `RELEASE.template.md`.
- Test suite awal `tests/test_studio.py` (12 unit test).

## [1.0.0] - 2026-12-23

### Ditambahkan
- Rilis perdana `app-studio-orchestrator` (standar `agentskills.io`) untuk Google Antigravity dan Hermes Agent.
- Pipeline Phase 0–5 (Kickoff, PRD/SRS, Architecture & ADR, Design System/Canvas, Parallel Build, QA 5 lapis).
- `scripts/agent_bus.py` (zero-reread state bus), `scripts/discover_skills.py`, dan `scripts/setup_hermes.py`.
- Profil Hermes 2-seat (`SOUL.builder.md`, `SOUL.studio-qa.md`) dan auto-generation `AGENTS.md` / `GEMINI.md`.
- Referensi `agent-roles.md`, `communication-protocol.md`, `design-and-canvas-workflow.md`, `model-routing.md`, `qa-protocol.md`, `recommended-skills.md`, dan `tech-stack-matrix.md`.
