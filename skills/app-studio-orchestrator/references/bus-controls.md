# Bus v1.2 • panduan operator

Gunakan Python 3.10+ dari root aplikasi. Mode AUDIT hanya membaca file langsung. Untuk sesi kerja, tentukan SKILL sesuai instalasi aktif. Contoh Bash untuk instalasi proyek.

```bash
SKILL="$PWD/.agents/skills/app-studio-orchestrator"
studio_bus() { python3 "$SKILL/scripts/agent_bus.py" "$@"; }
studio_bus doctor
studio_bus init --project "Aplikasi"
studio_bus task FR-01 doing --title "Alur utama"
studio_bus progress
```

Doctor mengecek executable di PATH, Git dan Node beserta package manager jika terdeteksi. Tambahkan --require pnpm jika wajib. Tidak menginstal apa pun. Init ulang otomatis menampilkan resume. Gunakan resume dan brief ROLE untuk membaca keputusan dan handoff terakhir. Status done perlu --evidence. Persentase adalah jumlah task done dibagi seluruh task tercatat, tanpa perkiraan untuk task yang belum didaftarkan.

## Persetujuan
Contoh di bawah adalah langkah terpisah. Tunggu keputusan nyata sebelum setiap gate. Ganti variabel dengan rujukan persetujuan tanpa data rahasia. Pakai --file berulang untuk seluruh artefak yang disetujui termasuk ekspor desain bila memakai Figma. Untuk lingkup tanpa perubahan visual gunakan catatan pengecualian yang disetujui dan desain acuan. Jangan membuat persetujuan otomatis.

```bash
studio_bus phase --set phase-1-product
studio_bus gate 1 --by "$OWNER" --evidence "$G1" --file docs/PRD.md --file docs/SRS.md
studio_bus phase --set phase-2-architecture
studio_bus gate 2 --by "$OWNER" --evidence "$G2" --file docs/ARCHITECTURE.md
studio_bus phase --set phase-3-design
studio_bus gate 3 --by "$OWNER" --evidence "$G3" --file docs/DESIGN_SYSTEM.md --file design/canvas.html
studio_bus phase --set phase-4-build
studio_bus phase --set phase-5-qa
studio_bus task FR-01 done --evidence docs/QA_REPORT.md
studio_bus gate 4 --by "$OWNER" --evidence "$G4" --file docs/QA_REPORT.md --sha "$(git rev-parse HEAD)"
```

Gunakan [kontrol rilis](release-controls.md) untuk Gate 5. Dokumen harus tersedia, tidak kosong dan tetap identik. CLI memeriksa berkas yang didaftarkan, bukan isi semantis laporan atau identitas pemberi izin. QA_BUG dan BLOCKER P0/P1 terbuka menahan promosi. Tiket kritis baru membatalkan Gate 4. Jika sudah ada kandidat, abort sebelum revisi atau gunakan incident setelah deploy. Perbarui laporan dan ulangi persetujuan. Setelah rilis terverifikasi kembali ke fase 4 atau sebelumnya untuk siklus berikutnya.

## Pemulihan dan kolaborasi
- State lama tetap dibaca. Jangan gunakan init --force. Bila belum ada riwayat gate, kembali ke phase-1-product dan daftarkan persetujuan terdahulu yang masih berlaku. Jika rilis lama sedang aktif, hentikan promosi, rekonsiliasi dengan provider dan gunakan abort hanya sebelum deployment. Jangan melakukan rollback hanya untuk migrasi.
- Saat QA gagal, kembali dari fase 5 ke fase 4 untuk satu putaran perbaikan. Mundur ke fase lebih awal juga dihitung. Putaran ketiga diblokir. Setelah eskalasi dan keputusan baru, jalankan studio_bus qa-reset --by "$OWNER" --evidence "$DECISION". Verifikasi produksi sukses mereset hitungan.
- Semua CLI yang berbagi folder bus lokal memakai lock OS serta penggantian file atomik untuk state dan log. Operasi lintas file tidak transaksional. Setelah proses terputus cocokkan log, state dan handoff. Gunakan satu penulis untuk worktree berbeda atau sinkronisasi cloud. Jangan menulis langsung ke JSON.
- setup_hermes.py menyimpan instalasi lama di studio-backups di samping folder skills masing-masing sebelum mengganti. Catat lokasi [backup]. Untuk memulihkan, tutup sesi, pindahkan instalasi baru keluar dari folder skills lalu kembalikan backup ke nama semula. Gunakan install_project.py untuk membatasi perubahan ke satu proyek.
