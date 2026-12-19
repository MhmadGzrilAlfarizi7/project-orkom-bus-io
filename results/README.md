# Hasil Eksperimen

Dihasilkan otomatis oleh `python src/main.py` (parameter default: `aging_threshold=5`, `starvation_limit=8`). Hasil bersifat deterministik: menjalankan ulang menghasilkan CSV yang sama persis. Satuan waktu adalah **siklus abstrak**, bukan waktu fisik.

## Isi folder

| Berkas | Isi |
| :--- | :--- |
| `summary_results.csv` | Ringkasan per workload × algoritma |
| `per_device_results.csv` | Rata-rata dan maksimum waktu tunggu per perangkat |
| `per_request_results.csv` | Waktu start, finish, dan tunggu tiap request |
| `timeline.csv` | Pemegang Grant pada tiap siklus |
| `threshold_sweep.csv` | Sweep `aging_threshold` (1, 2, 3, 5, 8, 12, 20) |
| `plot_per_device_wait.png` | Rata-rata tunggu per perangkat, per workload dan algoritma |
| `plot_timeline_*.png` | Timeline penggunaan bus pada workload burst (satu gambar per algoritma) |
| `plot_threshold_sweep.png` | Kurva trade-off: tunggu `P0` vs tunggu maksimum prioritas rendah |

## Ringkasan (aging_threshold = 5)

| Workload | Algoritma | Avg tunggu | Max tunggu | Max tunggu prio. rendah | Jain | Starvation (≥8) |
|:--|:--|--:|--:|--:|--:|--:|
| workload_1_balanced | fixed_priority | 0.0 | 0 | 0 | 1.0 | 0 |
| workload_1_balanced | round_robin | 0.0 | 0 | 0 | 1.0 | 0 |
| workload_1_balanced | priority_aging | 0.0 | 0 | 0 | 1.0 | 0 |
| workload_2_burst_high | fixed_priority | 9.67 | 37 | 37 | 0.6669 | 7 |
| workload_2_burst_high | round_robin | 7.67 | 15 | 4 | 0.7567 | 6 |
| workload_2_burst_high | priority_aging | 8.6 | 16 | 16 | 0.9007 | 10 |
| workload_3_heavy_random | fixed_priority | 14.88 | 33 | 33 | 0.6628 | 10 |
| workload_3_heavy_random | round_robin | 14.75 | 28 | 24 | 0.9806 | 13 |
| workload_3_heavy_random | priority_aging | 14.75 | 28 | 28 | 0.952 | 12 |
| workload_4_seeded_random | fixed_priority | 9.63 | 47 | 47 | 0.5638 | 11 |
| workload_4_seeded_random | round_robin | 9.47 | 32 | 19 | 0.9794 | 15 |
| workload_4_seeded_random | priority_aging | 9.4 | 22 | 22 | 0.8909 | 16 |

Rata-rata waktu tunggu per perangkat pada `workload_2_burst_high`:

| Algoritma | P0_CPU | P1_DMA | P2_STORAGE | P3_NETWORK |
|:--|--:|--:|--:|--:|
| fixed_priority | 0.88 | 13.75 | 23.0 | 37.0 |
| round_robin | 10.0 | 7.0 | 1.5 | 4.0 |
| priority_aging | 6.25 | 9.25 | 13.0 | 16.0 |

## Cara membaca hasil

- **Workload 1 adalah kontrol** tanpa kontensi. Semua algoritma memberi hasil identik, sehingga desain usulan tidak merusak kasus normal.
- **Throughput dan utilisasi bus sama** di semua algoritma, karena simulator tidak membiarkan bus menganggur selama ada antrean. Keduanya dilaporkan di `summary_results.csv` tetapi bukan pembeda desain.
- **Aging menurunkan waktu tunggu maksimum** dibanding Fixed Priority di workload 2, 3, dan 4 (37→16, 33→28, 47→22). Harganya, rata-rata tunggu `P0_CPU` naik (0,88→6,25 pada workload 2). Ini trade-off utama desain usulan.
- **Aging menaikkan Jain's fairness** dibanding Fixed Priority di semua workload kontensi. Namun Round-Robin memiliki Jain lebih tinggi di workload 3 (0,9806 vs 0,952) dan workload 4 (0,9794 vs 0,8909). Jain dihitung atas rata-rata tunggu per perangkat dan tidak memperhitungkan perbedaan jumlah request per perangkat.
- **`starvation_count` (ambang absolut 8) justru naik** pada aging dibanding Fixed Priority (7→10, 10→12, 11→16). Aging memindahkan antrean ke request prioritas tinggi sehingga lebih banyak request melewati ambang. Karena itu bukti anti-starvation memakai `Max tunggu prio. rendah`, tunggu per perangkat, dan Jain, bukan hitungan ini saja.
- **Round-Robin kompetitif.** Pada workload 2, 3, dan 4 waktu tunggu maksimum prioritas rendahnya sama atau lebih kecil daripada aging. Kelemahannya, Round-Robin tidak menghormati prioritas, sehingga CPU ikut antre (rata-rata tunggu `P0_CPU` 10,0 vs 6,25 di workload 2). Keunggulan aging bukan mutlak: ia mempertahankan prioritas CPU sambil membatasi starvation.
- **`aging_threshold` adalah parameter trade-off** (lihat `plot_threshold_sweep.png` dan `threshold_sweep.csv`). Nilai kecil lebih adil bagi `P2`/`P3` tetapi memperlambat `P0`. Nilai besar mendekati perilaku Fixed Priority.

## Batasan

- Semua angka berasal dari simulasi siklus abstrak dan **tidak** boleh diklaim sebagai waktu fisik.
- Workload berukuran kecil (13–30 request), sehingga hasil menggambarkan pola, bukan statistik umum.
- Perbandingan Round-Robin dan Priority + Aging bergantung pada workload dan nilai `aging_threshold`.

## Mengulang eksperimen

```bash
pip install -r requirements.txt
cd src
python main.py                        # menimpa berkas di results/
python main.py --aging-threshold 3    # contoh parameter lain
```
