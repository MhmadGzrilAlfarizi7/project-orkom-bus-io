# Dokumentasi Penggunaan AI Generatif

## 1. Alat yang digunakan
| Alat | Digunakan oleh | Untuk apa |
| :--- | :--- | :--- |
| Gemini (Google) | Muhamad Gazril Alfarizi | Memandu pengujian & simulasi lokal, pengelolaan repositori Git/GitHub (termasuk penyelesaian konflik *merge*), validasi format `workload_4`, serta menyusun draf ringkasan *peer review*, revisi `logbook.md`, dan revisi `penggunaan_ai.md`. |
| Claude (Anthropic), lewat antarmuka chat claude.ai | Afsha Dwi Shaputra | Menelaah repositori, menemukan kelemahan kode dan eksperimen, menulis ulang dan memperluas kode simulator, menulis tes, membuat draf dokumen, dan membuat diagram blok. |

## 2. Bagian yang dibantu AI

### A. Penggunaan AI oleh Muhamad Gazril Alfarizi (G1A025097)
| Bagian | Peran AI |
| :--- | :--- |
| Pengujian & eksekusi simulasi (`pytest` dan `main.py`) | Memandu perintah pengujian fungsional (27 tes lulus), simulasi ulang untuk menghasilkan CSV & grafik di `results/`, serta membantu memperbaiki kendala *path* direktori saat menjalankan skrip dari CMD. |
| Pengelolaan Git & GitHub (`project-orkom-bus-io`) | Memandu langkah `git status`, `add`, `commit`, `pull`, `push`, penyelesaian konflik *merge* (`git checkout --ours src/`), cara keluar dari editor Vim (`:wq`), serta pembersihan `src/__pycache__/` dari pelacakan Git. |
| Pemahaman struktur berkas repositori | Menjelaskan isi 11 berkas di folder `results/` (5 CSV, 5 grafik PNG, `README.md`) dan menjelaskan bahwa berkas `.pyc` adalah *bytecode* biner Python sehingga tidak tampil di pratinjau GitHub. |
| Penataan folder `docs/` | Memandu pemindahan dan pengunggahan berkas spesifikasi arsitektur, proposal, diagram blok, estimasi biaya logika, dan dokumen pendukung lainnya ke folder `docs/`. |
| Validasi `workloads/workload_4_seeded_random.csv` | Memeriksa format dan statistik dasar (30 *request*, distribusi perangkat/prioritas, rentang `arrival_cycle` dan `duration_cycles`), serta memastikan `main.py` tidak perlu dijalankan ulang setelah `git pull` yang hanya mengubah dokumentasi. |
| Dokumentasi *peer review* (`docs/peer_review_dan_revisi.md`) | Menyusun draf ringkasan dari dua lembar *peer review* (`LEMBAR_PEER_REVIEW_BUS.docx` oleh Aldi Mulya Fajar dan `LEMBAR_PEER_REVIEW_BUS_IO (1).docx` oleh A. Falzan Al Fajri. D) siap salin ke GitHub. |
| Revisi `logbook.md` dan `penggunaan_ai.md` | Menyusun draf penambahan daftar kontribusi Muhamad Gazril Alfarizi ke `logbook.md` dan menggabungkan dokumentasi penggunaan AI pada `penggunaan_ai.md`. |

### B. Penggunaan AI oleh Afsha Dwi Shaputra (G1A025101)
| Bagian | Peran AI |
| :--- | :--- |
| Telaah awal repositori | Menemukan kelemahan: `starvation_count` naik pada aging padahal max wait turun, throughput identik antar algoritma, Round-Robin belum ada, tes skenario 3 dan 6 lemah. |
| Kode awal simulator (Fixed Priority dan Priority + Aging) sebelum perubahan AI | Tidak dibuat AI dalam percakapan ini. |
| `src/simulator.py`: algoritma `round_robin`, validasi input, metrik per perangkat, p95, Jain, utilisasi, `max_wait_low_priority` | Menulis kode. |
| `src/main.py`, `src/plots.py` (opsi CLI, ekspor CSV, sweep `aging_threshold`, grafik) | Menulis kode. |
| `src/generate_workload.py` dan `workloads/workload_4_seeded_random.csv` (seed 42) | Menulis generator; data dibangkitkan dari kode. |
| `src/test_simulator.py` (30 tes: skenario, kasus batas, invarian, validasi) | Menulis tes. |
| `docs/spesifikasi_arsitektur.md`, `docs/proposal.md` (bagian pembaruan), README root, README `workloads/` dan `results/` | Menulis draf dan menyelaraskan dengan kode dan hasil. |
| `docs/diagram_blok.png` dan `diagram_blok.py` | Membuat gambar dan skrip. |
| `docs/estimasi_biaya_logika.md` | Menyusun estimasi manual (belum disintesis). |
| Kerangka `docs/penggunaan_ai.md`, `peer_review_dan_revisi.md`, `logbook.md` dan draf isi logbook | Menulis kerangka dan draf. |

## C. Penggunaan AI oleh Widad Abrar Ramadhan (G1A025111)

Bagian| Peran AI
Pemahaman proyek| Membantu memahami tujuan dan struktur proyek simulasi bus.
Dokumentasi| Membantu menyusun kalimat dan merapikan penjelasan dokumentasi proyek.
Pemahaman hasil simulasi| Membantu memahami hasil keluaran dan proses pengujian program.
Pengelolaan GitHub| Memberikan panduan mengenai cara mengunggah, mengedit, dan menyimpan file ke repository GitHub.
Pemeriksaan dokumen| Membantu memeriksa susunan dan kelengkapan dokumentasi sebelum dikumpulkan.

## 3. Verifikasi oleh pengguna
* Perintah Git, pengujian `pytest`, dan simulasi `main.py` dijalankan dan diverifikasi langsung oleh anggota kelompok pada lingkungan lokal serta dicek kembali tampilannya pada repositori GitHub.
* Ringkasan *peer review*, entri `logbook.md`, dan isi `penggunaan_ai.md` diperiksa ulang sebelum disimpan ke repositori.
