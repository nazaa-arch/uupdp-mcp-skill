# Catatan Putusan MK No. 151/PUU-XXII/2024 (Pasal 53 ayat (1) huruf b UU PDP)

> **Bukan nasihat hukum.** Catatan ini merangkum dampak operasional putusan Mahkamah Konstitusi terhadap logika pemetaan kontrol di katalog `uupdp-mcp-skill`.

- **Nomor Putusan:** Putusan Mahkamah Konstitusi Nomor 151/PUU-XXII/2024
- **Tanggal Pengucapan:** 30 Juli 2025
- **Sumber Resmi:** [Anotasi Putusan 151/PUU-XXII/2024 — MKRI](https://s.mkri.id/public/content/infoumum/undang/pdf/Anotasi_151_UU%20No.%2027%20thn%202022%20PDP%20-hype.pdf)

## Ringkasan Amar

Mahkamah Konstitusi menyatakan bahwa kata **"dan"** pada **Pasal 53 ayat (1) huruf b** Undang-Undang Nomor 27 Tahun 2022 tentang Pelindungan Data Pribadi bertentangan dengan UUD NRI Tahun 1945 dan tidak mempunyai kekuatan hukum mengikat secara bersyarat sepanjang tidak dimaknai **"dan/atau"**.

## Dampak pada Katalog & `map_system_to_controls`

Sebelum putusan MK, rumusan kata "dan" di akhir huruf b menimbulkan tafsir kumulatif (seolah organisasi baru wajib menunjuk DPO jika memenuhi seluruh kriteria sekaligus). Setelah 30 Juli 2025, kriteria Pasal 53 ayat (1) huruf a, b, dan c berlaku secara **alternatif (OR)**:

- `public_service = True` (pelayanan publik), **ATAU**
- `large_scale_monitoring = True` (pemantauan teratur dan sistematis dalam skala besar), **ATAU**
- `processes_specific_data = True` (pemrosesan skala besar Data Pribadi Spesifik dan/atau data tindak pidana).

Implementasi `ControlCatalog.map_system_to_controls()` di `uupdp_mcp/catalog.py` mengikuti bunyi pasca putusan ini.

## Kodifikasi dalam PP No. 33 Tahun 2026

Pada **Salinan Resmi PP No. 33 Tahun 2026** (`LNRI Tahun 2026 Nomor 88, TLNRI Nomor 7190`), **Pasal 142 ayat (1) huruf b** secara eksplisit memuat frasa **`"dan/atau"`** sehingga mengodifikasi Putusan MK No. 151/PUU-XXII/2024 dengan menggunakan istilah resmi **PPDP** (Pasal 1 angka 25) bagi Pengendali maupun Prosesor Data Pribadi.
