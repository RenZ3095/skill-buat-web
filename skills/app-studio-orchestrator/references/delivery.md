# Panduan rilis untuk orchestrator

## Sebelum coding
0. Tentukan mode audit, rencana, implementasi, staging, atau produksi dari permintaan. Untuk proyek lama periksa status Git, instruksi lokal, lockfile, skrip, CI, migrasi, platform, dan bukti tes terakhir. Pertahankan perubahan lokal. Jangan init ulang bus yang sudah ada. Untuk proyek baru ikuti fase 0. Gunakan satu penulis bus. Jika dua workspace terpisah, transfer ringkasan dan kontrak melalui kanal proyek yang disepakati. Jangan menganggap file lokal otomatis sinkron.
1. Pada PRD tetapkan pengguna, tujuan, satu alur bernilai, batas waktu, prioritas, metrik, dan yang ditunda. Setiap FR/NFR memiliki kondisi awal, aksi, hasil yang bisa diuji, serta tes terkait. Minta konfirmasi cakupan sesuai Gate 1.
2. Tambahkan ke ADR pilihan lingkungan, biaya, batas runtime, lokasi data, akses per peran, kontrak error, kebutuhan penyimpanan, cadangan, dan cara kembali ke versi sebelumnya. Konfirmasi Gate 2.
3. Tampilkan prototipe desktop dan HP, termasuk kondisi kosong, pemuatan, gagal, sukses, fokus keyboard dan reduced motion. Catat persetujuan Gate 3 beserta versi desain.
4. Kerjakan satu alur dari UI sampai penyimpanan. Pisahkan pemilik file dan sepakati kontrak sebelumnya. Uji input invalid, akses ditolak dan pengiriman ulang. Jika kontrak berubah, beri tahu pemilik tes dan UI. Gunakan bus sesuai protokol asli, ikuti release-controls.md untuk transisi fase 6–8.
5. Gunakan QA asli dan tautkan ID kebutuhan ke bukti dalam docs/QA_REPORT.md. Setelah dua putaran perbaikan gagal, laporkan blocker. Jangan melewati Gate 4.

## Fase 6 • Kandidat rilis
- Buat docs/releases/<versi>.md dari template. Untuk mode rencana cukup sebutkan bukti yang kelak dibutuhkan.
- Identifikasi SHA bersih dan runtime dari proyek. Susun CI sesuai platform repo. Pada pull request jalankan instalasi terkunci, lint, typecheck, unit, integrasi dengan DB uji, build produksi dan E2E. Gunakan perintah aktual manifest. Catat pemeriksaan yang belum tersedia. Jangan mengirim secret produksi ke job PR. Batalkan promosi jika tes kritis gagal atau belum dijalankan.
- Pisahkan preview dan produksi untuk database, storage, callback OAuth, webhook, email dan kredensial. Catat nama variabel saja. Validasi nilai saat runtime tanpa mencetak isinya. Pastikan bundle klien bebas kunci privat. Matikan notifikasi nyata di staging.
- Untuk Next.js/Vercel periksa root project, versi runtime, build command, cakupan env, domain dan target branch. Untuk Supabase cocokkan project ref dengan lingkungan, kebijakan akses tabel dan bucket, redirect URL serta urutan migrasi. Gunakan pipeline yang tersedia. Jangan membuat layanan berbayar tanpa izin.
- Jika ada migrasi, coba pada salinan uji tersanitasi. Tambah kolom kompatibel dahulu, isi data bertahap, verifikasi jumlah dan invariannya. Tunda penghapusan hingga versi sebelumnya tidak dibutuhkan. Pastikan cadangan dapat dipulihkan pada lingkungan terpisah. Catat durasi dan risiko kehilangan data.
- Deploy preview hanya dalam lingkup izin. Periksa versi, HTTPS, refresh deep link, aset, login, alur P0, persistensi, dan penolakan peran lain. Ambil bukti tanpa data pribadi. Jika hosting belum tersedia, catat LOCAL_ONLY dan jangan tandai staging lulus.
- Untuk Android gunakan build varian uji, emulator dan perangkat bila tersedia. Uji instalasi bersih, upgrade, migrasi lokal, izin ditolak dan jaringan putus. Simpan signing key di penyimpanan rahasia. Catat versionCode dan kanal distribusi uji.

## Fase 7 • Produksi
1. Tetapkan penanggung jawab, batas waktu intervensi, baseline error dan latensi, revisi stabil terakhir, serta kondisi penghentian. Periksa izin untuk target, revisi, perubahan data dan biaya. Jika SHA berubah, jalankan ulang pemeriksaan terdampak.
2. Pastikan hanya satu job deployment aktif. Jalankan migrasi kompatibel yang disetujui, periksa hasil, lalu promosikan artefak yang diuji. Jika env publik tertanam saat build, build ulang dari SHA sama dengan konfigurasi produksi dan ulangi tes artefak sebelum mengalihkan trafik.
3. Gunakan rollout bertahap jika didukung. Catat ID rilis, waktu WIB, domain atau kanal, dan bukti versi yang benar. Untuk Android gunakan distribusi bertahap pada kanal yang diizinkan. Status terkirim ke store berbeda dari tersedia bagi pengguna.

## Fase 8 • Verifikasi dan pemulihan
- Segera cek versi, TLS, halaman utama, error log, latensi, alur baca dan izin. Gunakan transaksi sintetis hanya pada ruang uji yang diizinkan. Jangan memicu pembayaran, pesan atau lamaran nyata. Bandingkan metrik dengan baseline pada akhir jendela pengamatan. Jika waktu sesi habis, laporkan pengamatan tertunda dan pemiliknya.
- Salah akses, stok salah, atau data hilang memicu penghentian rollout segera. Jika error atau latensi melampaui batas yang ditetapkan, hentikan perluasan trafik. Simpan bukti tersanitasi. Jalankan tindakan mitigasi yang telah diizinkan.
- Jika skema kompatibel, alihkan ke versi stabil terakhir dan ulangi smoke test. Jika tidak, batasi operasi tulis sesuai izin dan siapkan perbaikan maju. Jangan otomatis restore DB atau menghapus transaksi setelah backup. Rekonsiliasi perubahan sebelum pemulihan. Pada Android hentikan rollout dan siapkan build perbaikan dengan versionCode lebih tinggi.
- Perbarui catatan rilis dan kirim handoff internal sesuai protokol bus, maksimal 500 token. Isi dengan SHA, lingkungan, status, bukti, risiko, pemilik, dan langkah berikutnya. Gunakan status VERIFIED hanya bila seluruh cek wajib lulus.
