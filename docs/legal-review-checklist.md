# Legal Review Checklist (`uupdp_mcp/catalog`)

Dokumen ini mencatat kerangka dan status peninjauan katalog kontrol oleh peninjau berlatar belakang hukum ([issue #28](https://github.com/nazaa-arch/uupdp-mcp-skill/issues/28)) serta verifikasi Salinan Resmi PP No. 33 Tahun 2026.

- **Versi katalog saat ini:** `1.3.1`
- **Status review hukum:** `peer_reviewed_legal_background` (12 kontrol inti `v1.1.0` ditinjau rekan sejawat berlatar hukum; bukan pendapat hukum resmi / *legal opinion*)
- **Status verifikasi PP 33/2026:** `verified_official_copy` (dicocokkan langsung terhadap Salinan Resmi Kemensetneg RI 172 halaman, `SK No 291638 A`–`291852 A`, `LNRI Tahun 2026 Nomor 88, TLNRI Nomor 7190`, SHA-256 `314ab05b0657f638303a28cf62d606d669d805f58455e904061e8aacb5a86824`)
- **Reviewer:** Alvi Rahmawati, S.H. (Mahasiswi Magister Hukum — Rekan Sejawat; izin pencantuman nama diberikan)
- **Tanggal review:** `2026-12-24`
- **Arsip lengkap hasil tinjauan:** lihat [`docs/legal-review-2026-12-24.md`](legal-review-2026-12-24.md)
- **Pemetaan resmi PP 33/2026:** lihat [`docs/pp-33-2026-mapping.md`](pp-33-2026-mapping.md)

## Ruang Lingkup Peninjauan

1. **Ketepatan kutipan dan interpretasi pasal UU No. 27 Tahun 2022** pada 12 kontrol inti dibandingkan dengan teks resmi JDIH Komdigi — **Selesai ditinjau & dikoreksi pada katalog `v1.1.0`**; 9 kontrol tambahan (`v1.2.0`) disusun mandiri dari teks resmi UU 27/2022.
2. **Dampak Putusan MK No. 151/PUU-XXII/2024 (30 Juli 2025)** terhadap kriteria penunjukan PPDP/DPO pada `uupdp-053-dpo.yaml` dan logika alternatif (`OR`) di `ControlCatalog.map_system_to_controls()` — **Dikonfirmasi sesuai dan telah dikodifikasi secara eksplisit (`"dan/atau"`) dalam PP 33/2026 Pasal 142 ayat (1) huruf b**.
3. **Verifikasi nomor pasal pelaksana PP No. 33 Tahun 2026** — **Selesai (`verified_official_copy` pada katalog `1.3.1`)** berdasarkan Salinan Resmi Kemensetneg RI 172 halaman (`LNRI 2026 No. 88, TLNRI No. 7190`), termasuk daftar lengkap 9 SLA `3 x 24 jam`, definisi `Hari` = hari kerja, daftar pelanggaran Pasal 184 ayat (1), dan plafon/variabel denda Pasal 185 (dengan klausul Rp0,00/0% pada ayat (3)).
4. **Ketergantungan Lembaga PDP** — ditandai eksplisit (`lembaga_pdp_dependency: true`) pada kontrol yang menunggu Peraturan Lembaga (`006`, `010`, `034`, `043`, `046`, `053`, `056`), sementara kewajiban pokoknya tetap berlaku sesuai Pasal 223.
5. **Penggolongan Pasal 4 pada modul PII (`uupdp_mcp/pii.py`)** — label non-UU `"Data Kontak Pribadi"` dihapus dan diganti dengan keterangan penafsiran teknis Pasal 4 ayat (3).
