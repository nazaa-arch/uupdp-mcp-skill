# Catalog Changelog (`uupdp_mcp/catalog`)

Katalog kontrol memiliki versi SemVer tersendiri yang terpisah dari versi paket Python (`uupdp-mcp-skill`).

## [1.3.0] - 2026-12-27

### Changed
- **Verifikasi penuh pasal pelaksana PP No. 33 Tahun 2026 (LNRI Tahun 2026 Nomor 88, TLNRI Nomor 7190):** Seluruh 21 kontrol YAML dimutakhirkan dari `article_verification: pending_official_copy` menjadi `article_verification: verified_fulltext_lnri_2026_88` berdasarkan teks lengkap 12 Bab / 225 Pasal PP 33/2026 (ditetapkan & diundangkan 16 Juli 2026; mulai berlaku 16 Januari 2027 per Pasal 225).
- **Rujukan sanksi administratif disempurnakan:** `administrative_fine_ref` pada seluruh 21 kontrol merujuk `PP No. 33 Tahun 2026 Bab IX Pasal 184 ayat (2) huruf d dan Pasal 185 jo. Pasal 57 ayat (3) UU PDP`.
- **Dokumentasi *crosswalk* resmi:** Ditambahkan `docs/pp-33-2026-mapping.md` yang memetakan struktur 12 Bab / 225 Pasal PP 33/2026 dan tabel silang lengkap 21 kontrol `UU 27/2022 ↔ PP 33/2026`.

### Legal Review Log
- **12 kontrol inti (`1.1.0`):** `peer_reviewed_legal_background` oleh Alvi Rahmawati, S.H. (`2026-12-24`).
- **Pemetaan PP 33/2026 & 9 kontrol tambahan (`1.2.0`–`1.3.0`):** disusun mandiri oleh penulis dari teks lengkap UU 27/2022 dan PP 33/2026 (`LNRI 2026 No. 88, TLNRI No. 7190`).

## [1.2.0] - 2026-12-27

### Added
- **Ekspansi katalog dari 12 → 21 kontrol** untuk menindaklanjuti seluruh rekomendasi cakupan pada Pertanyaan 6 tinjauan hukum 2026-12-24 (disusun mandiri oleh penulis berdasarkan teks resmi UU No. 27 Tahun 2022):
  - `uupdp-016-processing-principles` — Pasal 16 ayat (1)–(2)
  - `uupdp-022-consent-form-validity` — Pasal 22 ayat (1)–(5)
  - `uupdp-025-children-disability-data` — Pasal 25 ayat (1)–(2) & Pasal 26 ayat (1)–(3)
  - `uupdp-029-data-accuracy-verification` — Pasal 29 ayat (1)–(2)
  - `uupdp-030-update-access-sla-3x24h` — Pasal 30 & Pasal 32 ayat (1)–(2)
  - `uupdp-031-ropa-processing-records` — Pasal 31 jo. Pasal 51 ayat (2)
  - `uupdp-036-confidentiality-supervision` — Pasal 36, Pasal 37, & Pasal 38 jo. Pasal 51 ayat (2)
  - `uupdp-040-withdrawal-halt-delay` — Pasal 40 ayat (1)–(2) & Pasal 41 ayat (1)–(3)
  - `uupdp-048-corporate-action-notice` — Pasal 48 ayat (1)–(3)

### Legal Review Log
- **12 kontrol inti (`1.1.0`):** `peer_reviewed_legal_background` oleh Alvi Rahmawati, S.H. (`2026-12-24`).
- **9 kontrol tambahan (`1.2.0`):** disusun mandiri oleh penulis dari teks resmi UU 27/2022 (menunggu peninjauan lanjutan sejawat hukum bila diperlukan; pasal pelaksana PP 33/2026 tetap `pending_official_copy`).

## [1.1.0] - 2026-12-24

### Changed
- **Koreksi prioritas `uupdp-006-data-subject-rights`:** Rujukan pasal diperluas dari `Pasal 6 s.d. Pasal 13` menjadi `Pasal 5 s.d. Pasal 13` (mencakup hak atas informasi di Pasal 5), dan ringkasan dilengkapi dengan hak keberatan keputusan otomatis (Ps. 10), penundaan/pembatasan (Ps. 11), gugatan & ganti rugi (Ps. 12), serta portabilitas data (Ps. 13).
- **Koreksi prioritas `uupdp-043-retention-deletion`:** Rujukan pasal diperluas menjadi `Pasal 42 s.d. Pasal 44`, ringkasan membedakan syarat pengakhiran pemrosesan (Ps. 42), penghapusan (Ps. 43), dan pemusnahan (Ps. 44), serta rumusan kewajiban tidak lagi mengklaim penghapusan wajib `"otomatis"` melainkan `"mekanisme pengakhiran, penghapusan, dan pemusnahan (yang dapat dilakukan secara otomatis atau terjadwal)"`.
- **Perbaikan presisi rumusan UU vs contoh teknis:**
  - `uupdp-010-automated-decision-optout`: kewajiban dirumuskan sebagai mekanisme keberatan atas keputusan pemrosesan otomatis; *opt-out* dan *human-in-the-loop* ditandai sebagai cara pemenuhan teknis yang disarankan.
  - `uupdp-034-dpia`: ringkasan dilengkapi seluruh kriteria Pasal 34 ayat (2) (evaluasi/penskoran/pemantauan sistematis, pencocokan/penggabungan data, dan pembatasan hak subjek data).
  - `uupdp-035-security-encryption`: enkripsi *at rest*/*in transit*, hak akses minimum, dan log audit ditandai sebagai contoh penerapan teknis Pasal 35 & Pasal 39.
  - `uupdp-046-breach-notification`: ditambahkan rujukan & ringkasan Pasal 46 ayat (3) (pemberitahuan kepada masyarakat dalam hal tertentu).
  - `uupdp-056-crossborder-transfer`: dipertegas sifat **berjenjang** (bukan pilihan bebas) pada Pasal 56 ayat (2)–(4).
- **Pembaruan lapisan PP No. 33 Tahun 2026:** Rumusan denda Pasal 185 dilengkapi frasa `"paling tinggi 2% dari pendapatan atau penerimaan tahunan terhadap variabel pelanggaran"` (`jo. Pasal 57 ayat (3) UU PDP`), penambahan indikasi pasal sumber sekunder pada `034` (Ps. 120–122), `046` (Ps. 114–119), dan `056` (Bab V ~Ps. 160 & Ps. 165) dengan tetap mempertahankan `article_verification: pending_official_copy`, serta klarifikasi kewajiban pokok yang tetap berlaku sebelum Lembaga PDP terbentuk.

### Legal Review Log
- **Status:** `peer_reviewed_legal_background` (tinjauan sejawat berlatar hukum selesai; bukan *legal opinion* resmi; nomor pasal PP 33/2026 masih menunggu pencocokan salinan resmi JDIH).
- **Reviewer:** Alvi Rahmawati, S.H. (Mahasiswi Magister Hukum — Rekan Sejawat; izin pencantuman nama diberikan).
- **Tanggal Review:** `2026-12-24`
- **Arsip Lengkap:** lihat `docs/legal-review-2026-12-24.md` (menutup issue #28).

## [1.0.0] - 2026-12-20

### Added
- 12 kontrol inti UU No. 27 Tahun 2022 (`uupdp-004` s.d. `uupdp-056`) dengan rujukan JDIH Komdigi.
- Catatan Putusan MK No. 151/PUU-XXII/2024 (30 Juli 2025) pada `uupdp-053-dpo.yaml`.
- Lapisan PP No. 33 Tahun 2026 (berlaku efektif 16 Januari 2027 berdasarkan Pasal 225; denda administratif Pasal 185; penandaan ketergantungan Lembaga PDP).
- Metadata manifes katalog (`manifest.yaml`) dengan versi katalog `1.0.0` dan skema `1.0.0`.

### Legal Review Log
- **Status:** `pending_external_legal_review` (belum ditinjau praktisi hukum independen; dilacak pada issue #28 / milestone `v1.1.0`).
- **Reviewer:** _belum ditetapkan_
- **Tanggal Review:** _belum dilakukan_
- **Daftar periksa review:** lihat `docs/legal-review-checklist.md`.
