# Workload

Setiap workload adalah daftar request bus dalam format CSV:

```csv
request_id,device_id,priority,arrival_cycle,duration_cycles
```

| Kolom | Arti |
| :--- | :--- |
| `request_id` | ID unik request (mis. `R1`) |
| `device_id` | Perangkat peminta: `P0_CPU`, `P1_DMA`, `P2_STORAGE`, `P3_NETWORK` |
| `priority` | Prioritas dasar; **0 = tertinggi**, 3 = terendah |
| `arrival_cycle` | Siklus kedatangan request (>= 0) |
| `duration_cycles` | Lama transaksi memegang bus dalam siklus (>= 1) |

Semua waktu dalam **siklus abstrak**. Pemuat (`load_workload`) menolak berkas dengan kolom hilang, nilai non-angka, durasi < 1, prioritas atau arrival negatif, dan `request_id` ganda.

## Daftar workload

| Berkas | Jumlah request | Peran | Karakter |
| :--- | --: | :--- | :--- |
| `workload_1_balanced.csv` | 10 | **Kontrol** | Trafik jarang tanpa kontensi. Semua algoritma memberi hasil identik (waktu tunggu 0). |
| `workload_2_burst_high.csv` | 15 | Uji utama | Burst `P0_CPU` berulang. Pada Fixed Priority, `P2` dan `P3` menunggu sangat lama. |
| `workload_3_heavy_random.csv` | 16 | Uji utama | Keempat perangkat meminta serentak di siklus 0, lalu trafik padat. |

Perbandingan antar algoritma selalu memakai **berkas yang sama** dan **kondisi awal yang sama** (bus kosong pada siklus 0), sehingga selisih hasil berasal dari algoritma arbitrasi, bukan dari data.

## Menambah workload baru

Simpan sebagai `workload_<nomor>_<nama>.csv` di folder ini. `main.py` otomatis memuat semua berkas berpola `workload_*.csv`, lalu jalankan ulang `python src/main.py`. Tes invarian di `test_simulator.py` juga otomatis berlaku untuk berkas baru.

Untuk membuat workload acak yang bisa diulang, tersedia `src/generate_workload.py` (opsional, tidak dipakai pada eksperimen utama):

```bash
cd src
python generate_workload.py --seed 42 --n 30 --out ../workloads/workload_4_seeded_random.csv
```
