# Dokumentasi Penggunaan AI Generatif

Panduan tugas mewajibkan: **dokumentasikan penggunaan, verifikasi model, dan lisensi**. File ini adalah kerangka. Bagian bertanda **[ISI]** harus diisi kelompok sendiri secara jujur.

## 1. Alat dan peran
| Alat | Digunakan oleh | Untuk apa |
| :--- | :--- | :--- |
| Claude (Anthropic) | **[ISI: nama anggota]** | Menganalisis repositori, menyarankan perbaikan, menulis ulang `simulator.py` (menambah round-robin, validasi, metrik), `main.py`, `plots.py`, `generate_workload.py`, `test_simulator.py`, serta draf dokumen di `docs/`, README, dan diagram blok. |
| **[ISI bila ada alat lain]** | | |

## 2. Bagian yang dibantu AI
| Bagian | Dibantu AI? | Dimodifikasi kelompok? | Yang memahami penuh |
| :--- | :--- | :--- | :--- |
| Algoritma Fixed Priority + Priority/Aging (versi awal) | **[ISI]** | **[ISI]** | **[ISI]** |
| Round-Robin, metrik per perangkat, Jain, sweep threshold | Ya | **[ISI]** | **[ISI]** |
| Tes (`test_simulator.py`) | Ya | **[ISI]** | **[ISI]** |
| Dokumen (`docs/`, README) | Ya (draf) | **[ISI]** | **[ISI]** |
| Gagasan kontribusi orisinal (Priority + Aging) | **[ISI: dari siapa?]** | | |

## 3. Bagaimana hasil diverifikasi
Isi dengan yang benar-benar dilakukan. Contoh bukti yang bisa dilampirkan:
- [ ] Menjalankan `python -m pytest -v`: semua tes lulus (**[ISI: tanggal, jumlah tes]**).
- [ ] Menghitung manual satu skenario kecil (mis. skenario 6) dan mencocokkannya dengan keluaran simulator.
- [ ] Menjalankan ulang `python main.py` dan memastikan CSV sama (hasil deterministik).
- [ ] Membaca dan menjelaskan fungsi `_pick_priority_aging`, `_pick_round_robin`, `jain_index` dalam kata-kata sendiri.
- [ ] Mengubah satu bagian kode (mis. mematikan aging) dan memastikan tes yang relevan gagal.
- [ ] **[ISI hal lain]**

## 4. Keterbatasan yang diketahui (sudah diverifikasi saat penyusunan)
- `starvation_count` dengan ambang absolut 8 naik pada desain aging; kelompok memakai `max_wait_low_priority`, waktu tunggu per perangkat, dan Jain sebagai bukti utama.
- Estimasi biaya logika bersifat manual, belum disintesis (lihat `estimasi_biaya_logika.md`).
- Throughput dan utilisasi identik antar algoritma (simulator *work-conserving*).

## 5. Lisensi dan orisinalitas
- Kode ditulis untuk tugas ini, tidak menyalin repositori lain. **[ISI: konfirmasi atau sebutkan sumber yang dirujuk]**
- Referensi konsep (mis. arbitrasi bus, aging): **[ISI: buku/artikel yang benar-benar dibaca, mis. Stallings, *Computer Organization and Architecture*, bab bus/I/O]**
- Lisensi repositori: **[ISI]**

## 6. Pernyataan
Seluruh anggota memahami desain dan dapat menjelaskannya pada ujian individu. **[ISI: nama dan tanggal]**
