# Arsip Tinjauan Hukum Katalog Kontrol UU PDP (`2026-12-24`)

Dokumen ini mengarsipkan hasil peninjauan berlatar hukum atas `uupdp-mcp-skill` (katalog `v1.0.0` → diperbarui menjadi `v1.1.0`, melacak penyelesaian [Issue #28](https://github.com/nazaa-arch/uupdp-mcp-skill/issues/28)).

> **Bukan pendapat hukum (*legal opinion*) atau jaminan kepatuhan.** Katalog ini tetap merupakan alat bantu teknis untuk tim rekayasa perangkat lunak dan kepatuhan.

## Identitas Peninjau

| Bidang | Keterangan |
|---|---|
| **Nama Peninjau** | Alvi Rahmawati, S.H. |
| **Kualifikasi** | Mahasiswi Magister Hukum |
| **Hubungan dengan Pembuat** | Rekan Sejawat |
| **Tanggal Tinjauan** | 24 Desember 2026 |
| **Izin Mencantumkan Nama** | Ya (`[X] Ya`) |
| **Acuan Verifikasi** | Teks resmi UU No. 27 Tahun 2022 (JDIH Komdigi), Putusan MK No. 151/PUU-XXII/2024, serta sumber sekunder/salinan daring PP No. 33 Tahun 2026 |

---

## Ringkasan Penilaian 12 Kontrol & Tindak Lanjut di Katalog `v1.1.0`

| No | ID Kontrol | Nomor Pasal | Ringkasan | Kewajiban | Bukti & Pertanyaan | Catatan Peninjau & Perbaikan di `v1.1.0` |
|---:|---|---|---|---|---|---|
| 1 | `uupdp-004-data-classification` | Sesuai | Sesuai | Sesuai | Sesuai | Seluruh butir sesuai Pasal 4 ayat (1)–(3). |
| 2 | `uupdp-006-data-subject-rights` | **Perlu koreksi** | **Perlu koreksi** | Sesuai | Sesuai | **Prioritas:** Rujukan diubah dari `Pasal 6 s.d. 13` menjadi **`Pasal 5 s.d. Pasal 13`** (hak informasi ada di Pasal 5). Ringkasan dilengkapi dengan keberatan keputusan otomatis (Ps. 10), penundaan/pembatasan (Ps. 11), gugatan & ganti rugi (Ps. 12), serta portabilitas data (Ps. 13). |
| 3 | `uupdp-010-automated-decision-optout` | Sesuai | Sesuai | **Perlu koreksi** | Sesuai | Istilah *opt-out* dan peninjauan manusia tidak disebut tegas dalam Pasal 10 UU; kewajiban dirumuskan ulang sebagai **mekanisme pengajuan keberatan**, dengan peninjauan manusia (*human-in-the-loop*) ditandai sebagai cara pemenuhan teknis yang disarankan (serta mengikuti PP 33/2026). |
| 4 | `uupdp-020-lawful-basis-consent` | Sesuai | Sesuai | Sesuai | Sesuai | Seluruh butir sesuai Pasal 20 ayat (1) dan ayat (2) huruf a. |
| 5 | `uupdp-027-purpose-limitation` | Sesuai | Sesuai | Sesuai | Sesuai | Seluruh butir sesuai Pasal 27 dan Pasal 28. |
| 6 | `uupdp-034-dpia` | Sesuai | **Perlu koreksi** | Sesuai | Sesuai | Ringkasan dilengkapi dengan seluruh kriteria Pasal 34 ayat (2): evaluasi/penskoran/pemantauan sistematis, pencocokan atau penggabungan sekelompok data, serta pemrosesan yang membatasi pelaksanaan hak Subjek Data Pribadi. |
| 7 | `uupdp-035-security-encryption` | Sesuai | Sesuai | **Perlu koreksi** | Sesuai | Enkripsi *at rest*/*in transit*, hak akses minimum, dan log audit tidak disebut tegas dalam Pasal 35 & Pasal 39 UU; kini ditandai secara eksplisit sebagai **contoh penerapan teknis**, bukan bunyi harfiah kewajiban UU. |
| 8 | `uupdp-043-retention-deletion` | **Perlu koreksi** | **Perlu koreksi** | **Perlu koreksi** | Sesuai | **Prioritas:** Rujukan diubah menjadi **`Pasal 42 s.d. Pasal 44`**. Ringkasan membedakan syarat pengakhiran pemrosesan (Ps. 42), penghapusan (Ps. 43), dan pemusnahan (Ps. 44). Kata `"otomatis"` pada kewajiban diubah menjadi `"mekanisme pengakhiran, penghapusan, dan pemusnahan (yang dapat dilakukan secara otomatis atau terjadwal)"`. |
| 9 | `uupdp-046-breach-notification` | Sesuai | Sesuai *(+saran)* | Sesuai | Sesuai | Ditambahkan rujukan dan ringkasan **Pasal 46 ayat (3)** mengenai kewajiban pemberitahuan kepada masyarakat dalam hal tertentu. |
| 10 | `uupdp-051-processor-governance` | Sesuai | Sesuai | Sesuai | Sesuai | Seluruh butir sesuai Pasal 51 dan Pasal 52. |
| 11 | `uupdp-053-dpo` | Sesuai | Sesuai | Sesuai | Sesuai | Dikonfirmasi sejalan dengan sifat alternatif (`"dan/atau"`) pasca Putusan MK No. 151/PUU-XXII/2024. |
| 12 | `uupdp-056-crossborder-transfer` | Sesuai | **Perlu koreksi** | Sesuai | Sesuai | Ringkasan dipertegas bahwa mekanisme Pasal 56 ayat (2)–(4) bersifat **berjenjang, bukan pilihan bebas**: kesetaraan pelindungan → jika tidak terpenuhi, pelindungan memadai & mengikat → jika tidak terpenuhi, persetujuan Subjek Data Pribadi. |

---

## Jawaban atas 6 Pertanyaan Khusus & Tindak Lanjut Teknis

1. **Penerapan Putusan MK No. 151/PUU-XXII/2024 pada Pasal 53 (DPO):**
   - *Temuan:* Sudah tepat. Kriteria Pasal 53 ayat (1) huruf a, b, dan c dirumuskan bersifat alternatif sejalan dengan pemaknaan `"dan/atau"` dalam Putusan MK No. 151/PUU-XXII/2024.
2. **Nomor Pasal Pelaksana PP No. 33 Tahun 2026:**
   - *Temuan:* Berdasarkan sumber sekunder dan salinan daring: DPIA pada **Pasal 120–122**; kegagalan pelindungan data pada **Pasal 114–119** (tenggat 3x24 jam di **Pasal 114 ayat (2)**); transfer ke luar negeri pada **Bab V** (mulai sekitar **Pasal 160**, mekanisme berjenjang di **Pasal 165**). Karena belum dicocokkan langsung dengan salinan resmi JDIH, field `article_verification` tetap dipertahankan sebagai `pending_official_copy` dengan mencantumkan indikasi pasal sumber sekunder tersebut secara transparan.
3. **Rumusan Denda Administratif 2% pada PP 33/2026 Pasal 185:**
   - *Temuan:* Angka dan nomor pasal cocok dengan sumber sekunder (`Pasal 185`, paling tinggi 2% dari pendapatan atau penerimaan tahunan), namun perlu menambahkan frasa **"terhadap variabel pelanggaran"** sesuai Pasal 57 ayat (3) UU PDP.
   - *Tindak lanjut:* `administrative_fine_ref` di seluruh 12 kontrol telah diperbarui menjadi `"PP No. 33 Tahun 2026 Pasal 185 jo. Pasal 57 ayat (3) UU PDP (denda administratif paling tinggi 2% dari pendapatan atau penerimaan tahunan terhadap variabel pelanggaran; menunggu pencocokan salinan resmi JDIH)"`.
4. **Ketergantungan pada Pembentukan Lembaga PDP:**
   - *Temuan:* Terutama kontrol 9 (`uupdp-046-breach-notification`, pelaporan ke Lembaga & aturan teknisnya) dan kontrol 12 (`uupdp-056-crossborder-transfer`, penilaian kesetaraan & aturan teknis transfer). Kontrol 6 (`uupdp-034-dpia`), 8 (`uupdp-043-retention-deletion`), dan 11 (`uupdp-053-dpo`) juga dapat terdampak peraturan Lembaga, **tetapi kewajiban pokoknya tidak perlu ditunda hanya karena Lembaga belum terbentuk**. Klarifikasi ini telah ditambahkan ke field `pp33_2026.notes`.
5. **Penggolongan PII (`NIK`, `NPWP`, `EMAIL`, `PHONE_ID`) terhadap Pasal 4 UU PDP (`uupdp_mcp/pii.py`):**
   - *Temuan:* Data keuangan pribadi (`NPWP`) pada Pasal 4 ayat (2) sudah tepat. `NIK`, `email`, dan `nomor HP` tidak disebut secara eksplisit dalam Pasal 4; penggolongan ke ayat (3) sebagai data yang dikombinasikan untuk mengidentifikasi seseorang merupakan penafsiran, sedangkan label **`"Data Kontak Pribadi"` bukan kategori dalam UU**.
   - *Tindak lanjut:* Label `"Data Kontak Pribadi"` dan `"Identitas Kependudukan"` pada `uupdp_mcp/pii.py` dihapus dan diganti menjadi `"UU PDP Pasal 4 ayat (3) - Data Pribadi Umum (data yang dikombinasikan untuk mengidentifikasi seseorang; penafsiran teknis)"`.
6. **Kewajiban Penting UU PDP di Luar 12 Kontrol Katalog Saat Ini:**
   - Peninjau mencatat sejumlah kewajiban UU PDP yang belum dicakup sebagai kontrol tersendiri dalam 12 kontrol inti `v1.1.0` (dicatat sebagai batasan cakupan katalog dan kandidat ekspansi rilis berikutnya):
     - Prinsip pemrosesan Data Pribadi (**Pasal 16**)
     - Syarat bentuk persetujuan tertulis atau terekam (**Pasal 22**)
     - Pemrosesan data anak dan penyandang disabilitas (**Pasal 25–26**)
     - Akurasi dan verifikasi Data Pribadi (**Pasal 29**)
     - Tenggat waktu pembaruan dan pemberian akses (**Pasal 30 dan Pasal 32**)
     - Kewajiban perekaman seluruh kegiatan pemrosesan / RoPA (**Pasal 31**)
     - Kerahasiaan dan pengawasan pihak yang terlibat pemrosesan (**Pasal 36–38**)
     - Penundaan dan penghentian pemrosesan setelah persetujuan ditarik (**Pasal 40–41**)
     - Pemberitahuan kepada Subjek Data Pribadi saat aksi korporasi penggabungan, pemisahan, pengambilalihan, peleburan, atau pembubaran (**Pasal 48**)

---

## Adendum Verifikasi Salinan Resmi PP No. 33 Tahun 2026 (`2026-12-27`, Katalog `v1.3.1`)

Catatan tinjauan `2026-12-24` di atas dipertahankan apa adanya sebagai arsip historis. Pada **`2026-12-27`** (rilis **`v1.3.1`** / Katalog **`1.3.1`**), status `pending_official_copy` pada seluruh **21 kontrol** telah diselesaikan menjadi **`verified_official_copy`** melalui pencocokan langsung dengan **Salinan Resmi Kemensetneg RI 172 halaman** (`SALINAN`, `SK No 291638 A`–`291852 A`, `LNRI Tahun 2026 Nomor 88` hlm. 120, `TLNRI Nomor 7190` hlm. 172, SHA-256 `314ab05b0657f638303a28cf62d606d669d805f58455e904061e8aacb5a86824`).

Koreksi rincian kecil atas catatan sumber sekunder butir 2 di atas:
- Pada `uupdp-046-breach-notification`, kewajiban tertulis **`3 x 24 jam`** kepada Subjek Data dan Lembaga berada pada **Pasal 114 ayat (1)**, sedangkan **Pasal 114 ayat (2)** mengatur titik mulai hitung (*"diketahui secara pasti, patut, dan wajar"*).
- Seluruh 9 tenggat `3 x 24 jam`, struktur 12 Bab / 225 Pasal, dan predikat sanksi Pasal 184 ayat (1) / Pasal 185 dirangkum lengkap di [`docs/pp-33-2026-mapping.md`](pp-33-2026-mapping.md).

