# Proposal Project Akhir: Organisasi dan Arsitektur Komputer

**Informatika — Fakultas Teknik, Universitas Bengkulu**  
**Judul Project:** Perancangan dan Evaluasi Model Arbitrasi Bus (*Priority + Aging*) untuk Pencegahan *Starvation* pada Beban Kerja Multi-Perangkat

## Anggota Kelompok & Peran
1. `Muhamad Gazril Alfarizi` / `G1A025097` — *Architecture Designer*
2. `Afsha Dwi Shaputra` / `G1A025101` — *Simulation Engineer*
3. `Widad Abrar Ramadhan` / `G1A025111` — *Performance Analyst*

## Komponen Proposal (Lampiran A)

| Komponen Proposal | Isian Kelompok |
| :--- | :--- |
| **Workload, masalah, dan desain awal** | Pada sistem komputer dengan satu *shared bus*, beberapa perangkat (*CPU*, *DMA*, *Storage*, dan *Network*) sering meminta akses bus secara bersamaan sehingga memerlukan *arbiter* agar tidak terjadi tabrakan data. Proyek ini menguji 3 *workload*: (1) trafik rendah/seimbang, (2) *burst* permintaan dari perangkat prioritas tinggi, dan (3) trafik padat acak. Desain awal (*baseline*) menggunakan **Fixed Priority Arbitration**, di mana perangkat berprioritas paling tinggi selalu diberi izin akses terlebih dahulu. |
| **Asumsi awal dan bukti yang dibutuhkan** | **Asumsi awal:** *Fixed Priority Arbitration* dianggap paling efektif karena sederhana dan selalu memprioritaskan perangkat paling kritis. **Bukti yang dibutuhkan:** Hasil simulasi pada kondisi terkontrol berupa rata-rata *waiting time*, *maximum waiting time*, *throughput* bus, dan jumlah kejadian *starvation* pada perangkat prioritas rendah di ketiga *workload*. |
| **Spesifikasi, diagram blok, dan simulator** | Simulasi dibangun menggunakan **Python** (skrip lokal yang dapat dijalankan ulang). **Input:** daftar *request* perangkat (ID perangkat, waktu datang, durasi pemakaian bus, tingkat prioritas), jenis algoritma arbitrasi, dan batas *aging*. **Output:** log pemakaian bus per siklus (*grant timeline*), rata-rata/maksimum *waiting time* per perangkat, *throughput*, jumlah *starvation*, dan grafik perbandingan. **Komponen diagram blok:** Jalur *Request* (`Req_0`–`Req_3`), *Request Queue*, *Arbiter Unit* (dengan *Aging Counter* pada desain usulan), Jalur *Grant* (`Gnt_0`–`Gnt_3`), dan *Shared Bus*. Detail lengkap tersedia pada `docs/spesifikasi_arsitektur.md`. |
| **Dua alternatif desain dan pilihan awal** | **Alternatif 1 (Baseline):** *Fixed Priority Arbitration* — biaya logika sangat rendah dan respons cepat untuk prioritas tinggi, tetapi berisiko menyebabkan *starvation* bagi perangkat prioritas rendah.<br>**Alternatif 2 (Pembanding):** *Round-Robin Arbitration* — membagi giliran secara bergilir agar adil dan bebas *starvation*, tetapi waktu tunggu perangkat prioritas tinggi dapat meningkat.<br>**Pilihan awal:** Membandingkan *Fixed Priority* sebagai *baseline* terhadap model arbitrasi usulan berbasis keadilan akses dengan kondisi *workload* dan kapasitas bus yang sama. |
| **Kontribusi inovasi dan metrik kinerja** | **Kontribusi inovasi:** Mekanisme **Priority + Aging** (peningkatan prioritas sementara berdasarkan lama waktu tunggu). Ketika *waiting counter* sebuah perangkat melewati ambang batas (*aging threshold*), prioritasnya naik sementara agar segera dilayani lalu di-reset setelah mendapat *grant*, sehingga *starvation* teratasi tanpa mengorbankan responsivitas perangkat penting pada trafik normal.<br>**Metrik kinerja:** (1) Rata-rata dan maksimum *waiting time* (siklus), (2) *Throughput* (transaksi/siklus), (3) Jumlah *starvation* / *fairness*, dan (4) Estimasi biaya logika relatif (jumlah *register*/*counter*/*mux*). |

---

## Pembaruan setelah eksperimen (refleksi atas asumsi awal)

Bagian di atas adalah proposal awal dan sengaja tidak diubah agar perubahan perspektif terdokumentasi. Berikut yang terjadi setelah simulasi dijalankan (rincian dan angka di `results/README.md`):

| Hal | Proposal awal | Setelah eksperimen |
| :--- | :--- | :--- |
| Asumsi *Fixed Priority* paling efektif | Dianggap paling efektif karena sederhana. | **Tidak didukung data** untuk perangkat prioritas rendah. Rata-rata tunggu `P3` (Fixed vs Aging): 37 vs 16 siklus pada `workload_2`, 30,75 vs 20,0 pada `workload_3`, dan 40,67 vs 17,0 pada `workload_4`. *Jain's fairness* naik dari 0,667 menjadi 0,901 (`workload_2`), 0,663 menjadi 0,952 (`workload_3`), dan 0,564 menjadi 0,891 (`workload_4`). Fixed tetap terbaik untuk `P0_CPU` (tunggu 0,88 vs 6,25 pada `workload_2`; 1,0 vs 10,8 pada `workload_3`; 2,31 vs 6,46 pada `workload_4`). |
| Alternatif 2 (Round-Robin) | Hanya dibahas konseptual. | Diimplementasikan dan diuji. Pada ketiga workload kontensi, *max wait* prioritas rendah Round-Robin lebih kecil daripada aging (4 vs 16, 24 vs 28, dan 19 vs 22 siklus pada `workload_2`, `workload_3`, `workload_4`), tetapi CPU kehilangan prioritasnya (tunggu rata-rata `P0_CPU` 10,0 vs 6,25 pada `workload_2`; 15,4 vs 10,8 pada `workload_3`; 10,62 vs 6,46 pada `workload_4`). |
| Metrik *starvation* | Jumlah request menunggu melebihi batas. | Hitungan dengan ambang absolut 8 **naik** pada aging di ketiga workload kontensi (7 → 10, 10 → 12, 11 → 16) walau *max wait* turun (37 → 16, 33 → 28, 47 → 22). Bukti utama diganti ke `max_wait_low_priority`, tunggu per perangkat, dan Jain; hitungan lama tetap dilaporkan. |
| Klaim "*starvation* teratasi" | Aging diharapkan menghilangkan *starvation*. | Diperhalus: aging **membatasi penantian terburuk** perangkat prioritas rendah, tetapi tidak meniadakan penantian. Bukti ada pada penurunan *max wait* dan `max_wait_low_priority`. |
| *Throughput* | Metrik pembanding. | Identik antar algoritma (simulator tidak membiarkan bus idle bila ada antrean); dilaporkan tetapi bukan pembeda. |
| Biaya logika relatif | Dijanjikan sebagai metrik (4). | Estimasi manual di `docs/estimasi_biaya_logika.md`: aging ≈ 8,8× Fixed Priority (≈ 280 vs ≈ 32 GE). Belum disintesis. |
| Jumlah workload | 3 (seimbang, *burst*, padat acak). | **4 workload**, semua dijalankan pada ketiga algoritma dengan kondisi awal sama: (1) seimbang sebagai **kontrol** tanpa kontensi (10 request), (2) *burst* prioritas tinggi (15 request), (3) padat acak dengan empat perangkat serentak di siklus 0 (16 request), dan (4) acak ber-*seed* 42 dengan beban mendekati jenuh (30 request, dibangkitkan oleh `src/generate_workload.py`). Daftar lengkap di `workloads/README.md`. |
| Metrik tambahan | — | p95 waktu tunggu, utilisasi bus, sweep `aging_threshold` (1–20) sebagai kurva trade-off. |

**Konsistensi lintas workload:** pola yang sama muncul pada ketiga workload kontensi (aging menurunkan *max wait* dan menaikkan *fairness* dengan harga tunggu `P0_CPU` yang lebih tinggi), sedangkan pada workload kontrol (`workload_1`) ketiga algoritma identik. Workload 4 dibangkitkan dengan satu *seed*, sehingga hasilnya tidak boleh dianggap sebagai statistik umum.

**Kesimpulan sementara:** *Priority + Aging* bukan solusi terbaik pada semua metrik. Nilainya terletak pada kemampuan mengatur trade-off antara responsivitas CPU dan batas penantian perangkat prioritas rendah melalui satu parameter, dengan biaya logika tambahan.

