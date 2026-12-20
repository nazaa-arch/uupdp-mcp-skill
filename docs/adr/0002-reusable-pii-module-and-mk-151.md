# ADR 0002: Modul PII Reusable dan Logika Alternatif Putusan MK 151/PUU-XXII/2024

- **Status:** Diterima
- **Tanggal:** 2026-12-20

## Konteks

1. Repo hilir seperti `uupdp-dataset-prompt-scanner` membutuhkan fungsi validasi/redaksi PII Indonesia tanpa harus bergantung pada detail internal CLI atau MCP server.
2. Putusan MK No. 151/PUU-XXII/2024 (30 Juli 2025) menyatakan kata "dan" pada Pasal 53 ayat (1) huruf b UU 27/2022 inkonstitusional sepanjang tidak dimaknai "dan/atau".

## Keputusan

1. Memisahkan validator, scanner, dan redactor PII Indonesia ke modul mandiri `uupdp_mcp/pii.py` (`validate_nik`, `validate_npwp`, `validate_phone_id`, `scan_pii`, `redact_pii`) sambil mempertahankan re-export di `uupdp_mcp/checker.py`.
2. Mengimplementasikan pemetaan `uupdp-053-dpo` di `ControlCatalog.map_system_to_controls()` dengan semantik alternatif (`OR`) atas `public_service`, `large_scale_monitoring`, dan `processes_specific_data`.

## Konsekuensi

- Validasi struktur NIK (kode provinsi Kemendagri + tanggal lahir + offset +40 perempuan) mengurangi false positive pada angka 16 digit acak, dengan keterbatasan tanpa konteks semantik yang didokumentasikan di `eval/results.json`.
- Pemetaan kewajiban DPO selaras dengan bunyi Pasal 53 pasca 30 Juli 2025.
