# uupdp-mcp-skill

[![CI](https://github.com/nazaa-arch/uupdp-mcp-skill/actions/workflows/ci.yml/badge.svg)](https://github.com/nazaa-arch/uupdp-mcp-skill/actions/workflows/ci.yml) ![Update](https://img.shields.io/badge/label-update%20%7C%202026--12--19-2ea44f) ![License: MIT](https://img.shields.io/badge/license-MIT-blue.svg)

Agent Skill & Model Context Protocol (MCP) server ringan untuk validasi kepatuhan **UU PDP (UU No. 27 Tahun 2022 tentang Pelindungan Data Pribadi)** di Indonesia — mencakup deteksi PII lokal (NIK, NPWP, nomor HP Indonesia, rekening, email), audit checklist kepatuhan, dan antarmuka CLI/MCP *agent-native* tanpa dependensi eksternal.

## Fitur Utama

- **Deteksi & Redaksi PII Indonesia**: Mendeteksi NIK (16 digit dengan validasi struktur kode wilayah/tanggal lahir), NPWP, nomor telepon Indonesia (`+62`/`08`), email, dan nomor kartu.
- **Audit Kepatuhan UU PDP**: Memeriksa kelengkapan dasar pemrosesan data (persetujuan eksplisit, tujuan spesifik, masa retensi, hak subjek data, dan notifikasi kebocoran data 3×24 jam sesuai Pasal 46 UU PDP).
- **MCP Server (JSON-RPC 2.0 over stdio)**: Siap dihubungkan ke agen AI (Claude Desktop, Antigravity, Cursor, dll.) melalui `python -m uupdp_mcp.mcp_server`.
- **Agent Skill (`SKILL.md`)**: Dilengkapi file skill standar agar agen coding tahu kapan dan bagaimana memanggil alat audit UU PDP.
- **Zero External Dependencies**: Hanya menggunakan pustaka standar Python 3.9+.

## Instalasi & Penggunaan

### 1. CLI
```bash
# Scan teks atau file untuk PII Indonesia
python -m uupdp_mcp.cli scan --text "NIK: 3578011508950001, HP: 081234567890"

# Redaksi (masking) PII otomatis
python -m uupdp_mcp.cli redact --file sample.txt

# Audit kepatuhan UU PDP dari file JSON metadata sistem
python -m uupdp_mcp.cli audit --config examples/sample_system.json
```

### 2. MCP Server (stdio)
```bash
python -m uupdp_mcp.mcp_server
```

Tools MCP yang tersedia:
- `scan_indonesian_pii` — mendeteksi PII Indonesia pada teks.
- `redact_indonesian_pii` — menyamarkan PII sebelum dikirim ke LLM atau log.
- `audit_uupdp_compliance` — menghitung skor kesiapan kepatuhan UU PDP beserta rekomendasi pasal terkait.

### 3. Menjalankan Tes
```bash
python -m unittest discover -s tests -v
```

## Lisensi

MIT License — lihat [LICENSE](LICENSE).
