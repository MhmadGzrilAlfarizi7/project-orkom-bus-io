# Peer Review dan Revisi Desain

Panduan mewajibkan **dua mahasiswa di luar kelompok** mereview, lalu **minimal satu aspek desain direvisi** berdasarkan hasil eksperimen atau umpan balik, dengan bukti.

## A. Paket untuk reviewer
Kirim: `README.md`, `docs/diagram_blok.png`, `docs/spesifikasi_arsitektur.md`, `results/README.md`, dan `results/plot_*.png`. Minta reviewer menjalankan `python -m pytest -v` dan `python main.py`.

### Formulir review (isi oleh reviewer)
| Pertanyaan | Jawaban |
| :--- | :--- |
| Nama / NPM / kelompok reviewer | |
| Apakah kode bisa dijalankan mengikuti README? Kendala apa? | |
| Apakah tujuan workload dan asumsi model jelas? | |
| Apakah klaim di `results/README.md` didukung data (tabel/grafik)? Ada klaim yang meragukan? | |
| Apakah trade-off (CPU lebih lambat vs prioritas rendah lebih adil) dijelaskan wajar? | |
| Satu kelemahan desain/eksperimen yang paling penting | |
| Satu saran konkret | |
| Skor 1–4: kejelasan / ketepatan teknis / orisinalitas | |

**Bukti:** simpan tangkapan layar atau berkas jawaban reviewer di `docs/peer_review/` (mis. `review_1.md`, `review_2.md`).

### Catatan pelaksanaan
| Reviewer | Tanggal | Cara (WA/tatap muka/GitHub issue) | Bukti |
| :--- | :--- | :--- | :--- |
| 1. **[ISI]** | | | |
| 2. **[ISI]** | | | |

## B. Kandidat revisi (pilih satu atau lebih berdasarkan **bukti**, jangan dipilih karena terlihat bagus)
| Kandidat | Dasar bukti | Cara menguji |
| :--- | :--- | :--- |
| Ubah `aging_threshold` default dari 5 ke nilai lain | `results/threshold_sweep.csv`: threshold kecil menurunkan max wait prioritas rendah tetapi menaikkan tunggu `P0` | Jalankan `python main.py --aging-threshold N` dan bandingkan `summary_results.csv` sebelum/sesudah |
| Batasi boost (mis. boost maksimum 1–2 level) agar `P0` tetap lebih terlindungi | Rata-rata tunggu `P0` naik ≈ 7× (workload 2) hingga ≈ 11× (workload 3) pada aging | Tambah parameter `max_boost` di `_effective_priority`, tambah tes, ulangi eksperimen |
| Aging kasar dengan prescaler global (lebih murah) | `estimasi_biaya_logika.md`: aging ≈ 9× biaya Fixed | Modelkan, bandingkan kinerja dan biaya |
| Ganti metrik starvation | `starvation_count` naik walau max wait turun | Definisikan ulang, laporkan hasil lama dan baru, jelaskan alasannya |

## C. Log revisi (isi setelah revisi dilakukan)
| Item | Isi |
| :--- | :--- |
| Aspek yang direvisi | **[ISI]** |
| Alasan / bukti pemicu (sebut file & angka) | **[ISI]** |
| Perubahan kode/dokumen (commit/hash) | **[ISI]** |
| Metrik **sebelum** | **[ISI]** |
| Metrik **sesudah** | **[ISI]** |
| Trade-off yang muncul | **[ISI]** |
| Apakah tes masih lulus? | **[ISI]** |
