# ADR 0001: Katalog Kontrol Berbasis YAML dengan Versi SemVer Terpisah

- **Status:** Diterima
- **Tanggal:** 2026-12-20

## Konteks

Pada baseline `v0.1.0`, kontrol UU PDP ditulis sebagai 7 tuple Python hardcoded di `uupdp_mcp/checker.py`. Pendekatan tersebut sulit diaudit oleh praktisi hukum, tidak mendukung metadata pasal/kutipan/PP 33/2026, dan tidak memungkinkan repo hilir mengetahui versi regulasi katalog secara independen dari perubahan kode.

## Keputusan

1. Menyimpan setiap kontrol sebagai berkas YAML terpisah di `uupdp_mcp/catalog/controls/*.yaml` dengan skema bertipe (`Control`, `ArticleCitation`, `Pp33Layer`).
2. Menambahkan `uupdp_mcp/catalog/manifest.yaml` dan `uupdp_mcp/catalog/CHANGELOG.md` dengan versi SemVer tersendiri (`get_catalog_version()`).
3. Mempertahankan `legacy_key` pada kontrol agar pemanggilan lama tetap dapat dipetakan.

## Konsekuensi

- Menambahkan satu dependensi runtime ringan (`PyYAML`).
- Memudahkan peninjauan diff oleh reviewer hukum dan konsumsi katalog dari 5 repo kepatuhan hilir.
