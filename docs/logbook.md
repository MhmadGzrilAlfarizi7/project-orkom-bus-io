# Logbook Kontribusi

| Nama / NPM | Aktivitas dan hasil |
| :--- | :--- |
| Muhamad Gazril Alfarizi / G1A025097 | Mengelola repositori GitHub `project-orkom-bus-io` (cabang `main`), menyelaraskan pembaruan kode dari anggota lain (`simulator.py`, `test_simulator.py`, `main.py`, `plots.py`, `generate_workload.py`), serta menyelesaikan konflik *merge* saat sinkronisasi. |
| Muhamad Gazril Alfarizi / G1A025097 | Menyiapkan dan menginstal dependensi Python (`pytest`, `matplotlib`, dll.) di lingkungan lokal, lalu menjalankan pengujian fungsional (`python -m pytest src/test_simulator.py`, 27 tes lulus) dan simulasi utama (`python src/main.py`) untuk menghasilkan ulang file CSV dan grafik terbaru di folder `results/`. |
| Muhamad Gazril Alfarizi / G1A025097 | Merapikan repositori dengan menghapus direktori `src/__pycache__/` dari pelacakan Git agar berkas biner Python tidak ikut tersimpan di GitHub. |
| Muhamad Gazril Alfarizi / G1A025097 | Memperbarui dokumentasi arsitektur dan berkas pendukung di folder `docs/` (`spesifikasi_arsitektur.md`, `proposal.md`, `diagram_blok.png`, `diagram_blok.py`, `estimasi_biaya_logika.md`, `peer_review_dan_revisi.md`, dan `penggunaan_ai.md`). |
| Muhamad Gazril Alfarizi / G1A025097 | Menambahkan `workloads/workload_4_seeded_random.csv` (30 *request* acak ber-*seed*) ke repositori, memverifikasi struktur datanya, serta menjalankan ulang pengujian dan simulasi agar hasil di folder `results/` mencakup keempat *workload*. |
| Muhamad Gazril Alfarizi / G1A025097 | Mengumpulkan, menyimpan, dan mengunggah dua bukti *peer review* dari mahasiswa di luar kelompok (`LEMBAR_PEER_REVIEW_BUS.docx` oleh Aldi Mulya Fajar dan `LEMBAR_PEER_REVIEW_BUS_IO (1).docx` oleh A. Falzan Al Fajri. D) ke `docs/peer_review/` serta memperbarui ringkasan masukan pada `docs/peer_review_dan_revisi.md`. |
| Muhamad Gazril Alfarizi / G1A025097 | Menyelaraskan kembali repositori lokal dengan pembaruan tim di GitHub (termasuk `laporan/Laporan OARKOM.pdf`, `results/README.md`, dan `workloads/README.md`) melalui *pull*, *merge*, dan *push* ke cabang `main`. |

#

| Nama / NPM | Aktivitas dan hasil |
| :--- | :--- |
| Afsha Dwi Shaputra / G1A025101 | Membaca panduan tugas dan menelaah kode awal (`simulator.py`, tes, hasil). Temuan: `starvation_count` justru naik pada aging walau max wait turun, throughput identik antar algoritma, Round-Robin belum diimplementasikan, dan tes skenario 3 dan 6 terlalu lemah. Temuan dijadikan daftar perbaikan (analisis dibantu AI, lalu saya periksa ulang dengan menjalankan kode). |
| Afsha Dwi Shaputra / G1A025101 | Mengimplementasikan algoritma `round_robin` (pointer giliran dan FIFO per perangkat) di `src/simulator.py`. Hasil: ketiga algoritma dapat dijalankan pada workload yang sama. |
| Afsha Dwi Shaputra / G1A025101 | Menambah validasi input (algoritma tidak dikenal, `aging_threshold < 1`, durasi/prioritas/arrival tidak valid, ID ganda, CSV rusak). Hasil: input salah ditolak dengan pesan yang jelas. |
| Afsha Dwi Shaputra / G1A025101 | Menambah metrik: waktu tunggu per perangkat, p95, Jain's fairness, utilisasi bus, dan `max_wait_low_priority`. Hasil: trade-off aging vs Fixed Priority dapat diukur per perangkat. |
| Afsha Dwi Shaputra / G1A025101 | Menulis `main.py` (opsi CLI, ekspor CSV hasil, sweep `aging_threshold` 1–20) dan `plots.py` (grafik per perangkat, timeline, kurva sweep). Hasil: seluruh eksperimen berjalan dengan satu perintah. |
| Afsha Dwi Shaputra / G1A025101 | Membuat `generate_workload.py` dan membangkitkan `workload_4_seeded_random.csv` dengan seed 42 (30 request). Hasil: workload acak yang dapat dibuat ulang persis. |
| Afsha Dwi Shaputra / G1A025101 | Memperkuat pengujian: memperbaiki skenario 3 dan 6, menambah skenario 7–13, tes invarian (4 workload × 3 algoritma), dan validasi input. Hasil: 30 tes lulus. |
| Afsha Dwi Shaputra / G1A025101 | Verifikasi model: mematikan aging sementara dan memastikan tes 3 dan 6 gagal, menjalankan ulang `python main.py` dan mencocokkan CSV (hasil deterministik), serta mencocokkan perilaku Fixed Priority dan aging dengan versi kode lama. |
| Afsha Dwi Shaputra / G1A025101 | Menjalankan eksperimen kinerja pada 4 workload dan membaca hasilnya bersama Anggota 3. Temuan: aging menurunkan max wait (37→16, 33→28, 47→22) dengan harga tunggu `P0_CPU` naik, dan Round-Robin kompetitif untuk prioritas rendah. |
| Afsha Dwi Shaputra / G1A025101 | Memperbarui dokumen teknis bersama anggota lain (`spesifikasi_arsitektur.md`, README `workloads/` dan `results/`) agar sesuai dengan kode dan hasil 4 workload. |

#

| Nama / NPM | Aktivitas dan hasil |
| :--- | :--- |
| Widad Abrar Ramadhan / G1A025111 | Menjalankan eksperimen kinerja untuk tiga algoritma arbitrasi (Fixed Priority, Round-Robin, Priority + Aging) pada 4 workload dengan kondisi awal yang sama. Hasil: berkas CSV ringkasan, per perangkat, per request, dan timeline di folder `results/`. |
| Widad Abrar Ramadhan / G1A025111 | Menyusun tabel metrik dan membandingkan hasil antar algoritma: rata-rata, maksimum, dan p95 waktu tunggu, Jain's fairness, utilisasi bus, serta waktu tunggu per perangkat. Hasil: tabel perbandingan yang dipakai di laporan dan README hasil. |
| Widad Abrar Ramadhan / G1A025111 | Menganalisis trade-off desain usulan. Temuan: aging menurunkan waktu tunggu maksimum (37→16, 33→28, 47→22) tetapi menaikkan rata-rata tunggu `P0_CPU`, dan Round-Robin kompetitif untuk perangkat prioritas rendah. |
| Widad Abrar Ramadhan / G1A025111 | Menganalisis metrik `starvation_count` yang justru naik pada aging dan memakai `max_wait_low_priority`, tunggu per perangkat, dan Jain sebagai bukti utama, dengan hitungan lama tetap dilaporkan. |
| Widad Abrar Ramadhan / G1A025111 | Membaca hasil sweep `aging_threshold` (1–20) dan kurva trade-off antara tunggu `P0` dan tunggu maksimum prioritas rendah sebagai dasar pemilihan nilai threshold. |
| Widad Abrar Ramadhan / G1A025111 | Mengirim paket project ke dua mahasiswa di luar kelompok untuk peer review dan mengumpulkan umpan balik tertulis. |
| Widad Abrar Ramadhan / G1A025111 | Memilih dan melakukan revisi desain berdasarkan bukti eksperimen dan umpan balik, lalu membandingkan metrik sebelum dan sesudah revisi serta mencatat trade-off yang muncul. |
| Widad Abrar Ramadhan / G1A025111 | Menyusun laporan kelompok (5–8 halaman): workload, asumsi, alternatif desain, diagram, implementasi, inovasi, hasil uji, metrik, trade-off, revisi, dan referensi. |
| Widad Abrar Ramadhan / G1A025111 | Menyusun slide presentasi (maksimal 8 slide) untuk paparan 5 menit, dan menyiapkan alur demo simulasi. |
