# Dokumentasi Penggunaan AI Generatif

## 1. Alat yang digunakan
| Alat | Digunakan oleh | Untuk apa |
| :--- | :--- | :--- |
| Claude (Anthropic), lewat antarmuka chat claude.ai.| Afsha Dwi Shaputra | Menelaah repositori, menemukan kelemahan kode dan eksperimen, menulis ulang dan memperluas kode simulator, menulis tes, membuat draf dokumen, dan membuat diagram blok.|

## 2. Bagian yang dibantu AI
| Bagian | Peran AI |
| :--- | :--- |
| Telaah awal repositori | Menemukan kelemahan: `starvation_count` naik pada aging padahal max wait turun, throughput identik antar algoritma, Round-Robin belum ada, tes skenario 3 dan 6 lemah |
| Kode awal simulator (Fixed Priority dan Priority + Aging) sebelum perubahan AI | Tidak dibuat AI dalam percakapan ini |
| `src/simulator.py`: algoritma `round_robin`, validasi input, metrik per perangkat, p95, Jain, utilisasi, `max_wait_low_priority` | Menulis kode |
| `src/main.py`, `src/plots.py` (opsi CLI, ekspor CSV, sweep `aging_threshold`, grafik) | Menulis kode |
| `src/generate_workload.py` dan `workloads/workload_4_seeded_random.csv` (seed 42) | Menulis generator; data dibangkitkan dari kode |
| `src/test_simulator.py` (30 tes: skenario, kasus batas, invarian, validasi) | Menulis tes |
| `docs/spesifikasi_arsitektur.md`, `docs/proposal.md` (bagian pembaruan), README root, README `workloads/` dan `results/` | Menulis draf dan menyelaraskan dengan kode dan hasil |
| `docs/diagram_blok.png` dan `diagram_blok.py` | Membuat gambar dan skrip |
| `docs/estimasi_biaya_logika.md` | Menyusun estimasi manual (belum disintesis) |
| Kerangka `docs/penggunaan_ai.md`, `peer_review_dan_revisi.md`, `logbook.md` dan draf isi logbook | Menulis kerangka dan draf | **[ISI: logbook final saya periksa dan sesuaikan dengan pekerjaan nyata]** 
