# uupdp-mcp-skill

[![CI](https://github.com/nazaa-arch/uupdp-mcp-skill/actions/workflows/ci.yml/badge.svg)](https://github.com/nazaa-arch/uupdp-mcp-skill/actions/workflows/ci.yml)

> **Status: dalam pengembangan (`v0.2.0` Fondasi).** API publik belum dibekukan sebelum `v1.0.0`.
>
> **Disclaimer bukan nasihat hukum:** Perangkat lunak dan katalog ini adalah alat bantu teknis untuk tim rekayasa dan kepatuhan, **bukan nasihat hukum**. Rujukan pasal mengacu pada teks resmi [UU No. 27 Tahun 2022 (JDIH Komdigi)](https://jdih.komdigi.go.id/produk_hukum/view/id/832/t/undangundang%2Bnomor%2B27%2Btahun%2B2022). Konsultasikan dengan praktisi hukum untuk penetapan kepatuhan resmi.

Katalog kontrol UU PDP (UU No. 27 Tahun 2022) dan alat bantu deteksi/redaksi PII Indonesia, diekspos melalui CLI, MCP server (JSON-RPC 2.0 over stdio), dan Agent Skill (`SKILL.md`).

## Quickstart (Teruji)

Prasyarat: Python 3.11–3.13 dan [`uv`](https://docs.astral.sh/uv/).

```bash
uv sync

# 1. Pindai PII Indonesia pada teks (menggunakan data sintetis)
uv run uupdp-mcp scan --text "NIK: 3578011508950001, HP: 081234567890"

# 2. Redaksi PII Indonesia pada teks
uv run uupdp-mcp redact --text "Email: budi@example.id, NPWP: 12.345.678.9-012.345"

# 3. Audit metadata sistem sintetis
uv run uupdp-mcp audit --config examples/sample_system.json

# 4. Jalankan MCP server (stdio)
uv run uupdp-mcp-server
```

## Pemeriksaan Kualitas

```bash
uv run ruff check .
uv run ruff format --check .
uv run mypy uupdp_mcp
uv run pytest --cov=uupdp_mcp --cov-fail-under=70
```

## Keterbatasan Saat Ini (`v0.2.0`)

- Deteksi PII masih berbasis ekspresi reguler (regex) untuk 4 kategori (`NIK`, `NPWP`, `PHONE_ID`, `EMAIL`) dan belum melakukan validasi kalender/wilayah NIK secara penuh atau deteksi konteks semantik (false positive/negative masih mungkin terjadi).
- Daftar kontrol di `uupdp_mcp/checker.py` masih 7 kontrol boolean dasar; katalog kontrol YAML terversi dengan rujukan UU 27/2022, catatan Putusan MK Pasal 53 ayat (1) huruf b, dan lapisan PP 33/2026 dijadwalkan pada `v0.3.0`.
- Data di `examples/sample_system.json` bersifat sintetis.

## Pengungkapan Bantuan AI

Versi awal (`v0.1.0`) dihasilkan secara otomatis sebagai prototipe. Proses audit, penulisan ulang, pengujian, dan dokumentasi mulai `v0.2.0` dikerjakan secara bertahap dengan bantuan agen coding AI, dengan setiap rilis melalui Pull Request dan pemeriksaan CI. Lihat [docs/audit-v0.1.0.md](docs/audit-v0.1.0.md) untuk catatan audit file-per-file.

## Lisensi

MIT License — lihat [LICENSE](LICENSE).
