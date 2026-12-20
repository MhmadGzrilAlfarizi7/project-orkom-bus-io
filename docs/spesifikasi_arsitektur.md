# Spesifikasi Arsitektur & Desain Sistem Arbitrasi Bus/I/O

## 1. Deskripsi Sistem & Ruang Lingkup
Sistem ini memodelkan satu *shared system bus* yang diakses oleh 4 perangkat *master* (`P0_CPU`, `P1_DMA`, `P2_STORAGE`, dan `P3_NETWORK`). Karena bus hanya dapat digunakan oleh satu perangkat pada satu waktu (*single-owner*), diperlukan unit **Arbiter** untuk mengatur giliran akses agar tidak terjadi tabrakan data (*bus contention*).

Simulasi bersifat **non-preemptive**: ketika sebuah perangkat mendapat sinyal izin (`Grant = 1`), perangkat tersebut memegang bus penuh hingga `duration_cycles` selesai.

## 2. Spesifikasi Input dan Output Simulator
- **Input:**
  - Berkas beban kerja CSV (`workloads/*.csv`) dengan kolom:
    - `request_id` (ID transaksi, mis. `R1`)
    - `device_id` (`P0_CPU`, `P1_DMA`, `P2_STORAGE`, `P3_NETWORK`)
    - `priority` (bilangan bulat `0`–`3`, dengan `0` = prioritas tertinggi)
    - `arrival_cycle` (siklus *clock* saat perangkat mulai mengirim `Req = 1`)
    - `duration_cycles` (lama pemakaian bus dalam siklus)
  - Parameter algoritma arbitrasi (`fixed_priority`, `round_robin`, atau `priority_aging`).
  - Parameter ambang batas *aging* (`aging_threshold`, mis. `5` siklus) untuk desain usulan.
- **Output:**
  - Log penggunaan bus per siklus (*timeline* siapa yang mendapat `Grant`) → `results/timeline.csv`.
  - Hasil per request (start, finish, waiting time) → `results/per_request_results.csv`.
  - Ringkasan per algoritma dan workload → `results/summary_results.csv` (definisi metrik di bagian 8).
  - Rata-rata dan maksimum waktu tunggu **per perangkat** → `results/per_device_results.csv`.
  - Sweep `aging_threshold` (kurva trade-off) → `results/threshold_sweep.csv`.
  - Grafik: `results/plot_*.png`.

### 2a. Workload Eksperimen
Seluruh algoritma dijalankan pada **empat workload yang sama** dengan kondisi awal yang sama (bus kosong pada siklus 0).

| Workload | Request | Peran | Karakter |
| :--- | --: | :--- | :--- |
| `workload_1_balanced.csv` | 10 | **Kontrol** | Trafik jarang tanpa kontensi. Semua algoritma harus identik (tunggu 0). |
| `workload_2_burst_high.csv` | 15 | Uji kontensi | *Burst* `P0_CPU` berulang; `P2`/`P3` terancam menunggu lama pada *Fixed Priority*. |
| `workload_3_heavy_random.csv` | 16 | Uji kontensi | Keempat perangkat meminta serentak di siklus 0, lalu trafik padat. |
| `workload_4_seeded_random.csv` | 30 | Uji kontensi (acak) | Dibangkitkan dengan *seed* 42 (`src/generate_workload.py`), beban mendekati jenuh; proporsi permintaan `P0` 40%, `P1` 30%, `P2` 15%, `P3` 15%, durasi acak 2–4 siklus. Dapat dibuat ulang persis. |

## 3. Diagram Blok Arsitektur

![Diagram blok arsitektur arbitrasi bus](diagram_blok.png)

*Gambar di atas dibuat oleh `docs/diagram_blok.py`. Versi teks (ASCII) di bawah dipertahankan sebagai ringkasan.*

```text
+------------------+       Req_0..Req_3       +-----------------------------+
|  Master Devices  | -----------------------> |        Arbiter Unit         |
|  - P0: CPU (0)   |                          |                             |
|  - P1: DMA (1)   |       Gnt_0..Gnt_3       |  Baseline: Fixed Priority   |
|  - P2: Storage(2)| <----------------------- |  Usulan  : Priority + Aging |
|  - P3: Network(3)|                          |  (dilengkapi Aging Counter) |
+------------------+                          +-----------------------------+
         |                                                   |
         | Data / Address                                    | Bus Grant Control
         v                                                   v
=============================================================================
                             SHARED SYSTEM BUS
=============================================================================

```
## 4. Perbandingan Alternatif Desain & Alasan Pilihan
| Kriteria | Alternatif 1: Fixed Priority (*Baseline*) | Alternatif 2: Round-Robin (*Pembanding*) | Desain Usulan: Priority + Aging (*Inovasi*) |
| :--- | :--- | :--- | :--- |
| **Prinsip Kerja** | Perangkat berprioritas tertinggi yang sedang meminta selalu didahulukan. | Setiap perangkat mendapat giliran secara melingkar (*cyclic*). | Berbasis prioritas, tetapi prioritas naik sementara bila waktu tunggu melewati `aging_threshold`. |
| **Kelebihan** | Logika sangat sederhana; latensi rendah untuk `P0_CPU`. | Sangat adil; tidak ada risiko *starvation*. | Responsif untuk `P0_CPU` saat trafik normal & mencegah *starvation* saat *burst*. |
| **Kelemahan** | Rentan *starvation* pada perangkat prioritas rendah (`P2`, `P3`). | Perangkat kritis seperti `P0_CPU` harus ikut antre sama rata. | Menambah kompleksitas kecil berupa *register/counter* waktu tunggu. |
| **Biaya Logika Relatif** | Sangat rendah (≈ 32 GE, 4 FF). | Rendah (≈ 60 GE, 6 FF; ≈ 1,9×). | Jauh lebih besar dari baseline (≈ 280 GE, 24 FF; ≈ 8,8×) karena 4 *aging counter* dan pembanding prioritas efektif. Estimasi manual, rincian dan batasannya di `estimasi_biaya_logika.md`. |

**Alasan Pilihan (hipotesis awal):** *Priority + Aging* dipilih sebagai desain usulan karena diharapkan menggabungkan responsivitas *Fixed Priority* dengan jaminan anti-*starvation* seperti *Round-Robin*.

**Temuan eksperimen (lihat `results/README.md`, workload 2, 3, dan 4):** aging memang membatasi penantian terburuk dibanding *Fixed Priority* (37 → 16, 33 → 28, 47 → 22 siklus) dan menaikkan *fairness* (Jain 0,667 → 0,901, 0,663 → 0,952, 0,564 → 0,891), tetapi (a) rata-rata tunggu `P0_CPU` naik (0,88 → 6,25, 1,0 → 10,8, 2,31 → 6,46), (b) *Round-Robin* memberi batas tunggu prioritas rendah yang lebih kecil pada ketiga workload (4, 24, 19 vs 16, 28, 22 siklus) dan Jain yang lebih tinggi pada workload 3 dan 4, dan (c) biaya logika aging jauh lebih besar. Jadi aging unggul untuk menjaga prioritas CPU sambil membatasi starvation, bukan unggul secara mutlak. Parameter `aging_threshold` mengatur titik trade-off.

## 5. Logika Desain *Baseline* (*Fixed Priority Arbitration*)
Alur keputusan per siklus *clock*:
1. Tambahkan semua *request* dengan `arrival_cycle == current_cycle` ke antrean tunggu (*pending queue*).
2. Jika bus sedang **sibuk** (`bus_busy_timer > 0`): kurangi timer sebesar `1`, perangkat aktif tetap memegang `Grant`.
3. Jika bus sedang **bebas** dan antrean tidak kosong:
   - Pilih *request* dengan nilai `priority` terkecil (paling tinggi).
   - Jika prioritas sama, gunakan aturan **FIFO** (`arrival_cycle` lebih kecil, lalu urutan `request_id`).
   - Berikan `Grant` ke perangkat terpilih selama `duration_cycles`.
4. Catat `waiting_time = current_cycle - arrival_cycle` untuk *request* yang baru dilayani.
5. Ulangi hingga semua *request* selesai diproses.

### 5a. Logika Round-Robin (alternatif pembanding)
Saat bus bebas dan antrean tidak kosong: mulai dari perangkat **setelah** pemenang terakhir (urutan `P0 → P1 → P2 → P3 → P0 ...`), pilih perangkat pertama yang memiliki request menunggu, lalu layani request **tertua (FIFO)** milik perangkat tersebut. Pointer giliran diperbarui ke perangkat pemenang.

### 5b. Logika Desain Usulan (*Priority + Aging*)
Pada setiap keputusan arbitrasi (bus bebas), untuk setiap request yang menunggu dihitung:

```text
wait           = current_cycle - arrival_cycle
boost          = wait // aging_threshold            (naik 1 level tiap aging_threshold siklus)
eff_priority   = max(0, priority - boost)
```

Pemenang = `eff_priority` terkecil; seri diselesaikan dengan `arrival_cycle` lalu `request_id` (FIFO).
*Aging counter* bersifat **per-request**: dimulai dari 0 saat request tiba dan hilang bersama request setelah dilayani. Artinya "reset setelah mendapat *grant*" terjadi otomatis, dan request baru dari perangkat yang sama **tidak** mewarisi boost (diverifikasi di tes skenario 6). `aging_threshold` harus `>= 1`; nilai 0 ditolak karena akan mematikan aging secara diam-diam. Untuk threshold sangat besar, perilakunya identik dengan *Fixed Priority* (tes 12).

## 6. Asumsi Model & Batas Simulasi
- Model berjalan dalam satuan siklus diskret (*abstract clock cycle*); tidak merepresentasikan waktu fisik dalam nanodetik.
- Tidak ada *propagation delay* pada kabel bus maupun *interruption/preemption* di tengah transaksi.
- Setiap transaksi memiliki ukuran data yang dianggap setara dengan `duration_cycles`.
- Simulator *work-conserving*: bus tidak idle selama ada request menunggu. Akibatnya `total_cycles`, `throughput`, dan `bus_utilization` **identik** antar algoritma pada workload yang sama; ketiganya dilaporkan, tetapi bukan pembeda desain.
- Workload 1 adalah **kontrol** tanpa kontensi (semua algoritma memberi hasil sama); workload 2, 3, dan 4 yang membedakan desain.
- Workload 4 dibangkitkan dengan *seed* tetap 42 (`python generate_workload.py --seed 42 --n 30 --out ../workloads/workload_4_seeded_random.csv`) dan hanya satu *seed*; kesimpulan dari workload ini menggambarkan pola, bukan statistik umum.
- Workload kecil (10–30 request); hasil tidak boleh digeneralisasi ke sistem nyata.

## 7. Skenario Uji Fungsional
Seluruh tes ada di `src/test_simulator.py` (`python -m pytest -v`).

| No | Skenario | Yang diverifikasi |
| :-- | :--- | :--- |
| 1 | **Akses tunggal** | Grant tanpa delay tambahan pada ketiga algoritma. |
| 2 | **Dua perangkat bersamaan** | `P0` menang atas `P2` pada *Fixed Priority*; `P2` menunggu tepat satu transaksi. |
| 3 | **Burst prioritas tinggi (`workload_2`)** | Aging menurunkan *max waiting time* dan *max wait* prioritas rendah secara **strik** dan menaikkan *fairness*; **harga**: rata-rata tunggu `P0_CPU` naik. (Catatan: jumlah request dengan tunggu ≥ 8 **tidak** turun, lihat bagian 8.) |
| 4 | **Kondisi *idle*** | Siklus idle tercatat benar; utilisasi bus = 4/7. |
| 5 | **Semua perangkat serentak (`workload_3`)** | Semua request selesai pada ketiga algoritma; grant pertama sesuai aturan. |
| 6 | **Aktivasi dan reset aging** | `P3` naik prioritas dan dilayani lebih awal (siklus 6 vs 9); request `P3` berikutnya tidak mewarisi boost. |
| 7 | **Rotasi Round-Robin** | Bergilir antar perangkat, FIFO dalam satu perangkat. |
| 8 | **Seri FIFO** | Prioritas dan arrival sama → urut `request_id`. |
| 9 | **Idle sebelum request pertama** | Waktu tunggu 0, siklus awal idle. |
| 10 | **Durasi minimum 1 siklus** | Transaksi 1 siklus berjalan benar. |
| 11 | **Workload kosong** | Tidak error; metrik nol. |
| 12 | **Threshold sangat besar** | Aging tidak pernah aktif, hasil identik *Fixed Priority*. |
| 13 | **Monotonisitas threshold** | Threshold kecil tidak memperburuk *max wait* prioritas rendah. |
| — | **Invarian** (4 workload × 3 algoritma = 12 kombinasi) | Tidak ada transaksi tumpang tindih, `start ≥ arrival`, semua request selesai sekali, jumlah siklus sibuk = total durasi, total siklus identik antar algoritma. |
| — | **Determinisme dan *seed*** | Simulasi menghasilkan *timeline* yang sama pada dua kali jalan; generator workload dengan *seed* sama menghasilkan data yang sama, *seed* berbeda menghasilkan data berbeda (dasar reproduksibilitas `workload_4`). |
| — | **Validasi input** | Algoritma/threshold/durasi/prioritas/ID tidak valid dan CSV rusak ditolak. |

## 8. Definisi Metrik
| Metrik | Definisi |
| :--- | :--- |
| `avg_waiting_time`, `max_waiting_time`, `p95_waiting_time` | Waktu tunggu per request `start_cycle - arrival_cycle` (siklus abstrak); p95 dengan *nearest-rank*. |
| `throughput` | Request selesai / total siklus. |
| `bus_utilization` | Siklus bus sibuk / total siklus. |
| `max_wait_low_priority` | Waktu tunggu maksimum request dengan `priority >= 2` (`P2`, `P3`). **Metrik utama untuk bukti anti-starvation** (batas atas penantian terburuk). |
| `jain_fairness` | Indeks Jain atas rata-rata waktu tunggu per perangkat: 1 = merata, 1/n = sangat timpang. *Keterbatasan:* tidak memperhitungkan perbedaan jumlah request per perangkat. |
| `starvation_count` | Jumlah request dengan tunggu ≥ `starvation_limit` (default 8). Ambang **absolut dan arbitrer**; pada beban jenuh, aging memindahkan antrean ke request prioritas tinggi sehingga hitungan ini dapat **naik** walaupun *max wait* turun. Dilaporkan apa adanya, tetapi tidak dipakai sendirian sebagai bukti. |

## 9. Ringkasan Hasil (aging_threshold = 5)
Angka lengkap dan cara membacanya ada di `results/README.md`. Ringkasan untuk workload kontensi:

| Workload | Metrik | Fixed Priority | Round-Robin | Priority + Aging |
| :--- | :--- | --: | --: | --: |
| `workload_2` | Max tunggu / max tunggu prio. rendah | 37 / 37 | 15 / 4 | 16 / 16 |
| | Jain | 0,667 | 0,757 | 0,901 |
| | Tunggu rata-rata `P0_CPU` | 0,88 | 10,0 | 6,25 |
| `workload_3` | Max tunggu / max tunggu prio. rendah | 33 / 33 | 28 / 24 | 28 / 28 |
| | Jain | 0,663 | 0,981 | 0,952 |
| | Tunggu rata-rata `P0_CPU` | 1,0 | 15,4 | 10,8 |
| `workload_4` | Max tunggu / max tunggu prio. rendah | 47 / 47 | 32 / 19 | 22 / 22 |
| | Jain | 0,564 | 0,979 | 0,891 |
| | Tunggu rata-rata `P0_CPU` | 2,31 | 10,62 | 6,46 |

Pada `workload_1` (kontrol) semua metrik tunggu bernilai 0 dan Jain bernilai 1 untuk ketiga algoritma.

