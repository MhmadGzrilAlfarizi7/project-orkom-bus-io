### Catatan pelaksanaan
| Reviewer | Tanggal | Skor | Bukti |
| :--- | :--- | :--- | :--- |
| 1. A. Falzan Al Fajri. D (Informatika) | 19 Desember 2026 | 28/30 | `docs/peer_review/LEMBAR_PEER_REVIEW_BUS_IO (1).docx` |
| 2. Aldi Mulya Fajar (Informatika) | 20 Desember 2026 | 27/30 | `docs/peer_review/LEMBAR_PEER_REVIEW_BUS.docx` |

### Ringkasan Masukan Reviewer

#### Reviewer 1: A. Falzan Al Fajri. D (19 Desember 2026) — 28/30
* **Yang sudah baik:** Struktur proyek lengkap dan transparan (diagram blok, proposal, spesifikasi, dan estimasi biaya tersedia). Tiga algoritma (`Fixed Priority`, `Round-Robin`, dan `Priority Aging`) diimplementasikan terpisah dengan validasi ketat, seluruh 27 tes `pytest` lulus, serta analisis *trade-off* jujur (termasuk kenaikan `starvation_count`, daya saing `Round-Robin`, *throughput* yang identik, dan estimasi biaya manual).
* **Perlu diperbaiki:**
  * Beberapa berkas yang dirujuk belum ada di arsip ZIP saat review: `workloads/workload_4_seeded_random.csv`, `README.md` utama, dan `requirements.txt`.
  * Inkonsistensi penamaan `Workload_3_heavy_random.csv` vs `workload_3_heavy_random.csv` serta keterangan jumlah *request* di README (tertulis 13–30, padahal *workload* 1–3 berisi 10, 15, dan 16 *request*).
  * Baru ada satu *workload* acak (`seed 42`) dan `docs/peer_review_dan_revisi.md` masih berisi `[ISI]`.
* **Saran konkret:** Lengkapi berkas yang hilang, jalankan ulang `python main.py` agar `results/` memuat 4 *workload* yang konsisten, tambahkan beberapa *seed* *workload* acak (mis. 5 *seed*), isi bukti *peer review* dan lakukan minimal satu revisi desain beserta metrik sebelum/sesudah, serta pertimbangkan sintesis biaya dengan Yosys/Logisim.

#### Reviewer 2: Aldi Mulya Fajar (20 Desember 2026) — 27/30
* **Yang sudah baik:** Struktur program rapi dengan pemisahan modul (`simulator.py`, `main.py`, `generate_workload.py`, `test_simulator.py`), perbandingan tiga algoritma jelas, fitur *Priority Aging* menarik, hasil eksperimen disajikan dalam CSV dan grafik yang informatif, serta seluruh 27 tes berhasil lulus.
* **Perlu diperbaiki:**
  * Belum ada `README.md` di folder utama dan file `requirements.txt` tidak ditemukan di dalam arsip ZIP.
  * Validasi input pada `load_workload()` belum membatasi `device_id` ke empat perangkat spesifikasi dan belum membatasi `priority` pada rentang `0–3`.
  * Interpretasi `fairness` dan `starvation_count` (yang bisa naik pada *Priority Aging* walau waktu tunggu maksimum turun) perlu ditonjolkan juga di ringkasan laporan.
* **Saran konkret:** Tambahkan `README.md` di folder utama (deskripsi, struktur folder, versi Python, dependensi, perintah menjalankan program/tes), perketat validasi `device_id` dan rentang `priority` beserta tesnya, serta perjelas arti tiap metrik di bagian hasil.
