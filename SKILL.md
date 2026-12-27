---
name: uupdp-compliance
description: Audit kode, payload API, dan arsitektur sistem terhadap katalog 21 kontrol UU PDP (UU No. 27/2022) dan lapisan PP 33/2026 serta mendeteksi/meredaksi PII Indonesia context-aware (NIK, NO_KK, NPWP/NITKU, PHONE_ID, EMAIL, PAYMENT_CARD, BANK_ACCOUNT_ID, BPJS_ID, PASSPORT_ID).
---

# UU PDP Control Catalog & Indonesian PII Guard Skill

> **Bukan nasihat hukum.** Katalog ini adalah alat bantu teknis untuk tim rekayasa dan kepatuhan. Verifikasi penetapan kepatuhan resmi bersama praktisi hukum.

Gunakan skill ini saat:
- Melakukan audit awal arsitektur atau fitur baru yang memproses data pribadi penduduk Indonesia.
- Memetakan profil sistem (peran pengendali/prosesor, transfer lintas negara, pemrosesan otomatis/AI, data spesifik) ke kontrol UU 27/2022 dan lapisan PP 33/2026.
- Memeriksa apakah log, prompt LLM, atau dataset mengandung PII Indonesia (`NIK`, `NO_KK`, `NPWP`/`NITKU`, `PHONE_ID` berpemisah, `EMAIL` standar & tersamar, `PAYMENT_CARD` Luhn, `BANK_ACCOUNT_ID`, `BPJS_ID`, `PASSPORT_ID`).

## Alur Audit Sistem Menggunakan Katalog

1. **Tentukan profil sistem** dalam JSON (peran `pengendali` atau `prosesor`, apakah ada `cross_border_transfer`, `automated_decision_making`, `processes_specific_data`, `public_service`, `large_scale_monitoring`, `high_risk_processing`).
2. **Petakan kontrol yang berlaku** dengan tool MCP `map_system_to_controls` atau CLI `uupdp-mcp catalog map --profile <profile.json>`.
3. **Telusuri detail tiap kontrol** dengan `get_control` (mengembalikan rujukan pasal JDIH, kewajiban, bukti yang diterima, pertanyaan asesmen, catatan Putusan MK Pasal 53 ayat (1) huruf b, dan lapisan PP 33/2026).
4. **Cari kewajiban spesifik** berdasarkan kata kunci dan peran menggunakan `search_obligations`.
5. **Pindai dan redaksi PII** pada sampel log/payload menggunakan `scan_indonesian_pii` dan `redact_indonesian_pii`.
6. **Catat keterbatasan**: nomor pasal pelaksana spesifik PP 33/2026 yang belum diverifikasi dari salinan resmi serta kontrol yang bergantung pada Lembaga PDP (yang belum terbentuk) ditandai secara eksplisit di output katalog.

## Tool MCP (`uupdp-mcp-server`)

| Tool | Kegunaan |
|---|---|
| `get_control` | Mengambil detail kontrol UU PDP berdasarkan ID kanonik (`uupdp-046-breach-notification`) atau `legacy_key`. |
| `search_obligations` | Mencari kewajiban UU PDP berdasarkan kata kunci dan filter peran (`pengendali`/`prosesor`). |
| `map_system_to_controls` | Memetakan profil sistem ke daftar kontrol UU PDP yang berlaku. |
| `scan_indonesian_pii` | Mendeteksi PII Indonesia multi-pola dengan penekanan false positive kontekstual (`context_aware`, opsional `require_nik_context`). |
| `redact_indonesian_pii` | Menyamarkan PII Indonesia sebelum masuk ke log atau prompt LLM (`context_aware`, opsional `require_nik_context`). |
| `audit_uupdp_compliance` | Menghitung skor kesiapan dari metadata boolean 7 kontrol dasar. |

## Perintah CLI (`uupdp-mcp`)

```bash
# Katalog kontrol
uupdp-mcp catalog map --profile system_profile.json
uupdp-mcp catalog get uupdp-053-dpo
uupdp-mcp catalog search --query "3x24" --role pengendali

# Deteksi & redaksi PII (gunakan data sintetis untuk contoh)
uupdp-mcp scan --file sample.txt
uupdp-mcp redact --file sample.txt

# Audit metadata cepat
uupdp-mcp audit --config examples/sample_system.json
```
