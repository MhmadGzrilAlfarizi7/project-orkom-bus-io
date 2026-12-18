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
  - Parameter algoritma arbitrasi (`fixed_priority` atau `priority_aging`).
  - Parameter ambang batas *aging* (`aging_threshold`, mis. `5` siklus) untuk desain usulan.
- **Output:**
  - Log penggunaan bus per siklus (*timeline* siapa yang mendapat `Grant`).
  - Rata-rata waktu tunggu (*average waiting time*) dan waktu tunggu maksimum (*max waiting time*) per perangkat.
  - *Throughput* bus (jumlah transaksi selesai per total siklus).
  - Jumlah kejadian *starvation* (permintaan yang menunggu melebihi batas wajar).

## 3. Diagram Blok Arsitektur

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
| **Biaya Logika Relatif** | Sangat rendah (komparator prioritas saja). | Rendah (pointer giliran + logika rotasi). | Rendah–sedang (komparator + 1 *aging counter* per perangkat). |

**Alasan Pilihan:** *Priority + Aging* dipilih sebagai desain usulan karena mampu menggabungkan responsivitas *Fixed Priority* dengan jaminan anti-*starvation* seperti *Round-Robin*.
