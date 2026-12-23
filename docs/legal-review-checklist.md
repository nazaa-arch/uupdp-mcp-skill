# Legal Review Checklist (`uupdp_mcp/catalog`)

Dokumen ini mencatat kerangka dan status peninjauan katalog kontrol oleh peninjau berlatar belakang hukum (milestone `v1.1.0` / [issue #28](https://github.com/nazaa-arch/uupdp-mcp-skill/issues/28)).

- **Versi katalog saat ini:** `1.1.0`
- **Status review hukum:** `peer_reviewed_legal_background` (ditinjau oleh rekan sejawat berlatar hukum; bukan pendapat hukum resmi / *legal opinion*, dan nomor pasal pelaksana PP 33/2026 masih `pending_official_copy` terhadap salinan resmi JDIH)
- **Reviewer:** Alvi Rahmawati, S.H. (Mahasiswi Magister Hukum — Rekan Sejawat; izin pencantuman nama diberikan)
- **Tanggal review:** `2026-12-24`
- **Arsip lengkap hasil tinjauan:** lihat [`docs/legal-review-2026-12-24.md`](legal-review-2026-12-24.md)

## Ruang Lingkup Peninjauan

1. **Ketepatan kutipan dan interpretasi pasal UU No. 27 Tahun 2022** pada 12 berkas di `uupdp_mcp/catalog/controls/*.yaml` dibandingkan dengan teks resmi JDIH Komdigi — **Selesai ditinjau & dikoreksi pada katalog `v1.1.0`**.
2. **Dampak Putusan MK No. 151/PUU-XXII/2024 (30 Juli 2025)** terhadap kriteria penunjukan DPO pada `uupdp-053-dpo.yaml` dan logika alternatif (`OR`) di `ControlCatalog.map_system_to_controls()` — **Dikonfirmasi sesuai**.
3. **Verifikasi nomor pasal pelaksana PP No. 33 Tahun 2026**: indikasi pasal dari sumber sekunder/salinan daring telah ditambahkan (DPIA Ps. 120–122; notifikasi 3x24 jam Ps. 114–119; transfer lintas negara Bab V ~Ps. 160 & Ps. 165; denda administratif Ps. 185 jo. Ps. 57 ayat (3) UU PDP terhadap variabel pelanggaran). Status `pending_official_copy` tetap dipertahankan sampai dicocokkan langsung dengan salinan resmi Lembaran Negara di JDIH.
4. **Ketergantungan Lembaga PDP**: dikonfirmasi terutama pada `uupdp-046-breach-notification` dan `uupdp-056-crossborder-transfer` (serta aturan teknis lanjutan pada `034`, `043`, `053`, tanpa menunda kewajiban pokoknya).
5. **Penggolongan Pasal 4 pada modul PII (`uupdp_mcp/pii.py`)**: label non-UU `"Data Kontak Pribadi"` dihapus dan diganti dengan keterangan penafsiran teknis Pasal 4 ayat (3).
