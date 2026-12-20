# Legal Review Checklist (`uupdp_mcp/catalog`)

Dokumen ini disiapkan untuk peninjauan katalog kontrol oleh praktisi atau orang berlatar belakang hukum (dilacak pada milestone `v1.1.0` / issue #28).

- **Versi katalog saat ini:** `1.0.0`
- **Status review hukum:** `pending_external_legal_review` (belum ditinjau praktisi hukum independen)
- **Reviewer:** _belum ditetapkan_
- **Tanggal review:** _belum dilakukan_

## Ruang Lingkup Peninjauan

1. **Ketepatan kutipan dan interpretasi pasal UU No. 27 Tahun 2022** pada 12 berkas di `uupdp_mcp/catalog/controls/*.yaml` dibandingkan dengan teks resmi JDIH Komdigi.
2. **Dampak Putusan MK No. 151/PUU-XXII/2024 (30 Juli 2025)** terhadap kriteria penunjukan DPO pada `uupdp-053-dpo.yaml` dan logika alternatif (`OR`) di `ControlCatalog.map_system_to_controls()`.
3. **Verifikasi nomor pasal pelaksana PP No. 33 Tahun 2026** dari salinan resmi Lembaran Negara (khususnya pasal DPIA, transfer lintas negara, dan tata cara notifikasi kegagalan pelindungan data) untuk mengganti status `pending_official_copy`.
4. **Ketergantungan Lembaga PDP**: konfirmasi kontrol mana yang implementasinya menunggu pembentukan dan peraturan teknis Lembaga PDP.
5. **Bahasa disclaimer**: pastikan seluruh output CLI, MCP, dan dokumentasi menyatakan dengan jelas bahwa katalog adalah alat bantu teknis dan bukan nasihat hukum.

## Cara Mencatat Hasil Review

Setelah peninjauan selesai:
1. Perbarui `review_status`, `reviewer`, dan `reviewed_at` di `uupdp_mcp/catalog/manifest.yaml`.
2. Tambahkan entri baru dengan nama reviewer dan tanggal review di `uupdp_mcp/catalog/CHANGELOG.md`.
3. Perbarui `eval/results.json` dan `README.md` pada rilis `v1.1.0`.
