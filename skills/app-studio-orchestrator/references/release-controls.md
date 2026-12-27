# Kontrol rilis
Ikuti [aturan bus](bus-controls.md) lebih dulu. Gunakan [panduan operasional](delivery.md) dan [catatan rilis](../templates/RELEASE.template.md). Untuk proyek baru pilih target hosting dalam ADR. Untuk proyek lama cocokkan dengan pipeline aktual. Pertahankan satu penulis bus per proyek.

| Pemilik | Keputusan dan bukti |
|---|---|
| devops-engineer | CI dan QA lulus, kandidat, migrasi dan hasil staging |
| release-manager | Izin eksplisit untuk SHA dan target, promosi, ID deployment |
| maintenance-agent | Smoke test, pemantauan, insiden, pemulihan |

Perintah berikut hanya mencatat fakta yang sudah diperiksa. CLI tidak memvalidasi keaslian bukti, memberi izin, atau menjalankan deployment. Terapkan pembatasan akses di provider dan CI. Isi EVENT dengan satu aksi pada satu waktu. TARGET adalah identitas tujuan produksi yang sama sepanjang siklus. EVIDENCE menunjuk bagian dokumen atau run terkait tanpa rahasia.

```bash
# Lengkapi Gate 1–4 sesuai bus-controls.md. Mulai di fase 5 yang sudah disetujui.
python3 "$SKILL/scripts/agent_bus.py" release "$EVENT" --sha "$(git rev-parse HEAD)" --target "$TARGET" --evidence "$EVIDENCE"
```

- candidate setelah QA Gate 4. stage-pass setelah staging lulus. stage-fail mengembalikan ke QA.
- approve hanya sesudah izin Gate 5 tercatat. deploy setelah promosi berhasil. verify sesudah verifikasi dan observasi lulus.
- abort sebelum deployment jika dibatalkan atau SHA berubah. Ulangi QA dengan SHA baru.
- incident jika promosi bermasalah atau verifikasi gagal. rollback setelah pemulihan tervalidasi, lalu QA ulang. Gunakan SHA kandidat bermasalah untuk mencatat kejadian dan tulis SHA pemulihan di bukti.
- STATE.json lama tetap terbaca. release dan release_history ditambahkan pada kandidat pertama. Simpan cadangan sebelum memakai versi baru. Gunakan status dan brief saat berpindah agen. Jangan memakai init --force untuk resume.

## Pilihan target
Pilih satu jalur yang cocok. Periksa dokumentasi vendor dan versi CLI sebelum membuat pipeline. Jangan menjalankan semua jalur.

- GitHub Actions. Buat job CI per PR dengan izin baca minimal dan tanpa secret produksi. Hubungkan job promosi ke environment terlindungi setelah CI hijau. Kunci konkurensi per target. Simpan SHA artefak dan hasil smoke test.
- Vercel dan Supabase. Ikuti delivery.md. Verifikasi env preview, tautan project dan redirect auth. Pulihkan versi aplikasi yang kompatibel dengan skema aktif.
- Cloudflare. Bedakan Pages statis dari Workers. Verifikasi preset build, binding dan kompatibilitas runtime pada preview. Simpan deployment ID stabil sebelum mengalihkan domain.
- Docker dan VPS Linux. Build image immutable, jalankan sebagai non-root, injeksi secret saat runtime. Uji health check pada port internal kedua, periksa TLS lalu alihkan reverse proxy. Pertahankan digest stabil dan volume persisten untuk pemulihan.
- Android. Ikuti delivery.md untuk signing, upgrade, internal testing, rollout dan mitigasi versi.

Jika staging atau izin tidak tersedia, hentikan promosi dan laporkan bukti yang kurang. Jangan menyebut cek yang belum dilakukan sebagai lulus.
