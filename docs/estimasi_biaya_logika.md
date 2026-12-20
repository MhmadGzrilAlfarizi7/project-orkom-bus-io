# Estimasi Biaya Logika Relatif

> **Status: estimasi manual tingkat struktural, belum disintesis.** Angka di bawah menghitung komponen dengan bobot asumsi, **bukan** luas silikon atau jumlah gerbang hasil sintesis. Gunakan hanya untuk membandingkan ketiga desain secara *relatif*. Anggota yang menggambar rangkaian atau mensintesisnya (mis. Yosys/Logisim) dipersilakan mengoreksi angka ini.

## Asumsi
- 4 master, prioritas 2 bit, `aging_threshold` T = 5.
- Unit: **GE** (gate equivalent, kira-kira satu gerbang NAND2). Asumsi bobot: 1 flip-flop (FF) = 6 GE; gerbang dasar = 1 GE.
- Biaya yang **sama di semua desain** tidak dihitung: *busy timer* durasi transaksi, antarmuka bus.
- Dihitung hanya unit arbiter (bukan master dan bus).

## Rincian komponen

| Komponen | Fixed Priority | Round-Robin | Priority + Aging |
| :--- | :--- | :--- | :--- |
| Grant register (one-hot, 4 FF) | 4 FF | 4 FF | 4 FF |
| Pointer giliran terakhir (2 FF) | — | 2 FF | — |
| Aging: wait counter 3 bit + boost level 2 bit per perangkat (×4) | — | — | 20 FF |
| Logika pemilih (perkiraan kasar) | ≈ 8 GE (*priority encoder* 4 jalur) | ≈ 24 GE (rotasi mask + encoder) | ≈ 40 GE (pohon pembanding 2 bit, 3 unit + mux) |
| Logika aging per perangkat (inkrementer 3 bit, komparator `== T-1`, inkrementer jenuh 2 bit, pengurang jenuh, reset) | — | — | ≈ 24 GE × 4 = 96 GE |
| **Total FF** | 4 | 6 | 24 |

## Skor relatif

| Desain | FF × 6 GE | Logika | **Total (GE)** | Relatif thd. Fixed |
| :--- | --: | --: | --: | --: |
| Fixed Priority | 24 | 8 | **≈ 32** | 1,0× |
| Round-Robin | 36 | 24 | **≈ 60** | ≈ 1,9× |
| Priority + Aging | 144 | 136 | **≈ 280** | ≈ 8,8× |

**Sensitivitas:** jika FF dianggap 4 GE (bukan 6), hasilnya ≈ 24 : 48 : 232 GE, rasio aging terhadap Fixed ≈ 9,7×. Kesimpulan kualitatifnya tidak berubah: **aging kira-kira satu orde besaran lebih mahal daripada Fixed Priority**, terutama karena 20 FF tambahan.

## Interpretasi (untuk laporan)
- Pernyataan awal di spesifikasi, bahwa biaya aging "rendah–sedang", perlu dibaca relatif: terhadap Fixed Priority biayanya jauh lebih besar, tetapi nilai absolutnya tetap kecil (ratusan GE) dibanding bus dan master. Ini bagian dari trade-off: **keadilan dan batas penantian terburuk dibayar dengan logika dan register tambahan.**
- Pembayaran itu tidak gratis di sisi kinerja juga: rata-rata tunggu `P0_CPU` naik (lihat `results/README.md`).

## Biaya vs manfaat pada workload eksperimen
Perbandingan antara tambahan logika aging (≈ 8,8× Fixed Priority) dan manfaat yang terukur di simulasi (`aging_threshold = 5`):

| Workload | Max tunggu Fixed → Aging | Penurunan | Tunggu `P0_CPU` Fixed → Aging |
| :--- | :--- | --: | :--- |
| `workload_2` | 37 → 16 | 56,8% | 0,88 → 6,25 |
| `workload_3` | 33 → 28 | 15,2% | 1,0 → 10,8 |
| `workload_4` | 47 → 22 | 53,2% | 2,31 → 6,46 |

Manfaatnya bervariasi antar workload (15–57%) sementara biaya logikanya tetap. Pada `workload_1` (tanpa kontensi) manfaatnya nol. Ini bahan untuk laporan: aging paling bernilai pada beban yang benar-benar berkontensi, dan hanya satu *seed* acak (workload 4) yang diuji.

## Opsi hemat (BELUM disimulasikan, jangan diklaim sebagai hasil)
*Aging kasar*: satu prescaler global (3 FF) yang berdetak tiap T siklus, dan tiap perangkat hanya menyimpan boost level 2 bit yang naik saat prescaler berdetak selama perangkat menunggu. Perkiraan: ≈ 15 FF (90 GE) + ≈ 92 GE logika ≈ **182 GE**. Perilakunya berbeda dari model sekarang (waktu menunggu diukur terhadap detak global, bukan terhadap kedatangan request), jadi harus dimodelkan dan dibandingkan dulu sebelum dijadikan klaim. Ini kandidat yang baik untuk **revisi desain** bila kelompok ingin mengurangi biaya.

## Batasan model terhadap perangkat keras
1. Model mengurus beberapa request yang mengantre per perangkat dengan *aging counter* **per request**. Perangkat keras dengan satu saluran `Req` per perangkat hanya punya satu counter per perangkat, yang ter-reset saat perangkat diberi Grant. Request berikutnya dari perangkat yang sama yang sudah menunggu akan mulai menghitung dari nol, sehingga di perangkat keras ia sedikit kurang diuntungkan dibanding model.
2. Pemutus seri di model adalah `arrival_cycle` lalu `request_id`. Perangkat keras sederhana biasanya memakai urutan indeks perangkat. Dampaknya terhadap metrik belum diuji.
3. Karena itu hasil simulasi ini **tidak boleh diklaim sebagai kinerja perangkat keras nyata**; ia memodelkan perilaku logis arbitrasi dalam siklus abstrak.
