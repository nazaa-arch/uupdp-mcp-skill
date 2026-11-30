---
name: uupdp-compliance
description: Audit kode, payload API, dan dokumentasi sistem terhadap kepatuhan UU PDP (UU No. 27/2022) serta mendeteksi/meredaksi PII Indonesia (NIK, NPWP, nomor HP, email).
---

# UU PDP Compliance & Indonesian PII Guard Skill

Gunakan skill ini saat:
- Memeriksa apakah log, prompt, atau dataset mengandung data pribadi penduduk Indonesia (NIK, NPWP, HP).
- Meninjau arsitektur fitur baru yang menyimpan/memproses data pengguna di Indonesia.

## Perintah CLI
- Scan PII: `python -m uupdp_mcp.cli scan --file <path>`
- Redaksi PII: `python -m uupdp_mcp.cli redact --file <path>`
- Audit Sistem: `python -m uupdp_mcp.cli audit --config <system_metadata.json>`
