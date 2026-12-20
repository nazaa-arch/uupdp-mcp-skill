# uupdp-mcp-skill

[![CI](https://github.com/nazaa-arch/uupdp-mcp-skill/actions/workflows/ci.yml/badge.svg)](https://github.com/nazaa-arch/uupdp-mcp-skill/actions/workflows/ci.yml)

Agent Skill & Model Context Protocol (MCP) server ringan untuk validasi kepatuhan **UU PDP (UU No. 27 Tahun 2022 tentang Pelindungan Data Pribadi)** di Indonesia — mencakup deteksi PII lokal (NIK, NPWP, nomor HP Indonesia, email), audit checklist kepatuhan, dan antarmuka CLI/MCP.

> **Disclaimer:** Proyek ini adalah alat bantu teknis dan **bukan nasihat hukum**. Rujukan pasal mengacu pada teks resmi [UU No. 27 Tahun 2022 di JDIH Komdigi](https://jdih.komdigi.go.id/produk_hukum/view/id/832/t/undangundang%2Bnomor%2B27%2Btahun%2B2022).

## Fitur Utama

- **Deteksi & Redaksi PII Indonesia**: Mendeteksi pola regex untuk NIK (16 digit), NPWP berformat titik-strip, nomor telepon seluler Indonesia (`+62`/`62`/`08`), dan alamat email.
- **Audit Kepatuhan UU PDP**: Memeriksa kelengkapan 7 kontrol dasar pemrosesan data (termasuk notifikasi kegagalan pelindungan data 3×24 jam pada Pasal 46 UU 27/2022).
- **MCP Server (JSON-RPC 2.0 over stdio)**: Dapat dihubungkan ke klien MCP melalui `python -m uupdp_mcp.mcp_server`.
- **Agent Skill (`SKILL.md`)**: Dilengkapi file skill standar untuk agen coding.

## Instalasi & Penggunaan

### 1. CLI
```bash
uv run uupdp-mcp scan --text "NIK: 3578011508950001, HP: 081234567890"
uv run uupdp-mcp redact --file sample.txt
uv run uupdp-mcp audit --config examples/sample_system.json
```

### 2. MCP Server (stdio)
```bash
uv run uupdp-mcp-server
```

### 3. Menjalankan Tes
```bash
uv run pytest
```

## Lisensi

MIT License — lihat [LICENSE](LICENSE).
