---
name: uupdp-compliance
description: Audit kode, payload API, dan arsitektur sistem terhadap katalog 21 kontrol UU PDP (UU No. 27/2022) dan pasal resmi terverifikasi PP 33/2026 (verified_official_copy, LNRI 2026 No. 88) serta mendeteksi/meredaksi PII Indonesia context-aware dengan normalisasi adversarial, confidence scoring, dan NER opsional.
---

# UU PDP Control Catalog & Indonesian PII Guard Skill

> **Bukan nasihat hukum.** Katalog ini adalah alat bantu teknis untuk tim rekayasa dan kepatuhan. Verifikasi penetapan kepatuhan resmi bersama praktisi hukum.

Gunakan skill ini saat:
- Melakukan audit awal arsitektur atau fitur baru yang memproses data pribadi penduduk Indonesia.
- Memetakan profil sistem (peran pengendali/prosesor, transfer lintas negara, pemrosesan otomatis/AI, data spesifik, data anak/disabilitas, aksi korporasi) ke 21 kontrol UU 27/2022 dan pasal terverifikasi PP 33/2026.
- Memeriksa apakah log, prompt LLM, atau dataset mengandung PII Indonesia (`NIK`, `NO_KK`, `NPWP`/`NITKU`, `PHONE_ID` termasuk berpemisah & dieja, `EMAIL` standar & tersamar, `PAYMENT_CARD` Luhn, `BANK_ACCOUNT_ID`, `BPJS_ID`, `PASSPORT_ID`, serta `PERSON_ID`/`ADDRESS_ID` bila NER diaktifkan).

## Alur Audit Sistem Menggunakan Katalog

1. **Tentukan profil sistem** dalam JSON (peran `pengendali` atau `prosesor`, apakah ada `cross_border_transfer`, `automated_decision_making`, `processes_specific_data`, `public_service`, `large_scale_monitoring`, `high_risk_processing`, `processes_children_data`, `processes_disability_data`, `vulnerable_subjects`, `corporate_action`).
2. **Petakan kontrol yang berlaku** dengan tool MCP `map_system_to_controls` atau CLI `uupdp-mcp catalog map --profile <profile.json>`.
3. **Telusuri detail tiap kontrol** dengan `get_control` (mengembalikan rujukan pasal JDIH, kewajiban, bukti yang diterima, pertanyaan asesmen, catatan Putusan MK Pasal 53 ayat (1) huruf b, dan pasal pelaksana PP 33/2026 berstatus `verified_official_copy` terhadap Salinan Resmi Kemensetneg RI 172 halaman `LNRI 2026 No. 88, TLNRI No. 7190`).
4. **Cari kewajiban spesifik** berdasarkan kata kunci dan peran menggunakan `search_obligations`.
5. **Pindai dan redaksi PII** pada sampel log/payload menggunakan `scan_indonesian_pii` dan `redact_indonesian_pii` (dukung `include_confidence`, `min_confidence`, dan `enable_ner`).
6. **Catat keterbatasan**: kontrol yang masih bergantung pada aturan teknis Lembaga PDP ditandai secara eksplisit melalui `lembaga_pdp_dependency: true`.

## Tool MCP (`uupdp-mcp-server`)

| Tool | Kegunaan |
|---|---|
| `get_control` | Mengambil detail kontrol UU PDP berdasarkan ID kanonik (`uupdp-046-breach-notification`) atau `legacy_key`. |
| `search_obligations` | Mencari kewajiban UU PDP berdasarkan kata kunci dan filter peran (`pengendali`/`prosesor`). |
| `map_system_to_controls` | Memetakan profil sistem ke daftar kontrol UU PDP yang berlaku. |
| `scan_indonesian_pii` | Mendeteksi PII Indonesia multi-pola dengan penekanan false positive kontekstual, normalisasi adversarial, opsi `include_confidence`, `min_confidence`, dan `enable_ner`. |
| `redact_indonesian_pii` | Menyamarkan PII Indonesia sebelum masuk ke log atau prompt LLM (`context_aware`, `require_nik_context`, `min_confidence`, `enable_ner`). |
| `audit_uupdp_compliance` | Menghitung skor kesiapan dari metadata boolean 7 kontrol dasar. |

## Perintah CLI (`uupdp-mcp`)

```bash
# Katalog kontrol
uupdp-mcp catalog map --profile system_profile.json
uupdp-mcp catalog get uupdp-053-dpo
uupdp-mcp catalog search --query "3x24" --role pengendali

# Deteksi & redaksi PII (gunakan data sintetis untuk contoh)
uupdp-mcp scan --file sample.txt --include-confidence --min-confidence 0.75
uupdp-mcp scan --text "Bapak Budi Santoso, Jl. Sudirman No. 12" --ner
uupdp-mcp redact --file sample.txt

# Audit metadata cepat
uupdp-mcp audit --config examples/sample_system.json
```
