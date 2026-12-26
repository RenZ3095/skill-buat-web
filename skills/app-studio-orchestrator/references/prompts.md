# Prompt untuk Antigravity dan Codex

## Pembuka bersama • salin ke kedua agen
Gunakan app-studio-orchestrator dari skills/app-studio-orchestrator/SKILL.md atau lokasi instalasinya. Baca references/delivery.md. Jika skill tidak ditemukan, laporkan lokasi yang diperiksa. Gunakan bahasa Indonesia. Audit hanya repo yang tersedia. Jangan instal plugin atau mengubah akun. Bedakan hasil terverifikasi dan asumsi. Ikuti Gate 1–5, kontrak dan bus asli. Jika hanya satu agen tersedia, kerjakan peran secara berurutan tanpa mengklaim review independen. Mulai dengan fase 0–1 dan berhenti pada Gate 1. Berikan cakupan, estimasi, risiko dan pilihan pemangkasan. Gunakan dokumen yang sudah ada.

Contoh sprint historis yang dapat disesuaikan, gunakan hanya jika diminta. Sprint Fajar 27 Des 2026–10 Jan 2027 maksimal 75 jam termasuk QA dan rilis. Usulan awal 22 jam undangan (27–31 Des), 30 jam POS (1–7 Jan), 8 jam MaKer (8–9 Jan), 5 jam katalog dan demo (10 Jan), 10 jam cadangan tersebar. Kerjakan berurutan. Sisihkan waktu pengujian sebelum menambah fitur. Kalau terlambat kurangi template ekstra, batasi POS ke toko, lalu tunda peningkatan MaKer. Proyek berikutnya masuk backlog 30/60/90 hari berdasarkan permintaan pelanggan, biaya, dan penggunaan ulang. Pertimbangkan Event Management, Booking, Kost, Laundry, Service, Invoice, HRIS, Website Builder, Freelancer, Client Portal, AI Interview, Finance Tracker, School, AI Customer Service, Document Assistant, Social Media, Digital Marketplace dan alat mikro. Jangan implementasikan backlog dalam sprint.

## Pilih satu brief per repo
- Undangan. Audit proyek wisuda. Target dua template berbasis konfigurasi untuk wisuda dan pernikahan, landing harga, WhatsApp, personalisasi tamu, galeri, countdown dan RSVP. Uji tautan nama dengan karakter khusus, RSVP ulang sesuai aturan, persistensi setelah refresh, isolasi acara dan pembukaan di HP. Gunakan data contoh. Target siap ditawarkan setelah validasi.
- POS. Demo toko dahulu, preset kafe jika cukup waktu. Owner kelola produk, kasir mencari barang, checkout tunai, struk dan laporan. Uji stok 1 dengan dua checkout bersamaan, hanya satu sukses. Kirim ulang permintaan yang sama, pastikan satu transaksi dan satu pengurangan stok. Uji uang kurang, pembulatan, penolakan akses kasir dan kesesuaian total laporan. Tanpa uang nyata. Target staging demo.
- MaKer. Pertahankan stack lama. Audit cari → detail → lamar → status. Pilih satu masalah kritis yang bisa diperbaiki dan diuji. Cek persistensi, lamaran ganda dan privasi CV antar akun uji. Laporkan langkah yang belum tersedia. Target regresi lulus di lingkungan uji.

## Antigravity • pemilik produk dan visual
Pimpin PRD/SRS dan prototipe. Setelah Gate 2, buat Canvas atau Figma dengan token, inventaris komponen, alur sukses dan gagal di HP serta desktop. Setelah Gate 3 implementasikan UI pada area yang disepakati. Serahkan versi kontrak, daftar file dan bukti visual. Jangan ubah migrasi.

## Codex • pemilik teknis dan integrasi
Audit stack dan skrip. Setelah Gate 1 pimpin ADR, kontrak API, skema dan rencana uji. Setelah Gate 3 kerjakan backend, tes, integrasi dan CI. Pisahkan branch bila paralel. Review hasil UI terhadap FR. Jalankan QA fase 5 dan laporkan bukti Gate 4. Siapkan staging dan rilis sesuai delivery.md. Jangan menimpa UI atau menganggap staging sebagai izin produksi.

## Lanjut sesi
Baca status bus, handoff terakhir dan diff terkait. Sebutkan fase, persetujuan yang sudah ada, pemilik file dan blocker. Lanjutkan pekerjaan yang diizinkan sampai gerbang berikut. Laporkan perubahan, tes aktual, sisa jam estimasi dan handoff maksimal 500 token.

## Rilis
Untuk [produk] siapkan kandidat [SHA] ke [target]. Isi catatan rilis dari templates/RELEASE.template.md. Cocokkan CI dan QA dengan SHA. Verifikasi staging, jelaskan risiko migrasi dan prosedur rollback. Jika belum ada izin produksi yang cocok, berhenti sebelum promosi. Setelah izin tersedia ikuti fase 7–8 dan berikan bukti versi live, smoke test, metrik, serta pekerjaan yang tertunda.
