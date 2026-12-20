# uupdp-mcp-skill

[![CI](https://github.com/nazaa-arch/uupdp-mcp-skill/actions/workflows/ci.yml/badge.svg)](https://github.com/nazaa-arch/uupdp-mcp-skill/actions/workflows/ci.yml)

> **Status: dalam pengembangan (`v0.5.0` Review dan konsumsi).** API publik belum dibekukan sebelum `v1.0.0`.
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

## Hasil Evaluasi (`eval/results.json`)

Evaluasi dijalankan secara deterministik lewat `uv run python eval/run_eval.py` pada dataset sintetis `eval/dataset.json` (14 kasus PII + 4 skenario pemetaan katalog):

| Metrik | Hasil | Interval Kepercayaan 95% (Wilson) |
|---|---|---|
| PII Precision (TP=11, FP=1) | 91.67% | 64.61% – 98.51% |
| PII Recall (TP=11, FN=1) | 91.67% | 64.61% – 98.51% |
| PII Exact Case Accuracy (12/14) | 85.71% | 60.06% – 95.99% |
| Catalog Mapping Accuracy (4/4) | 100.00% | 51.01% – 100.00% |

**Keterbatasan yang terungkap dari evaluasi:**
- **False positive tanpa konteks (`pii-14`):** angka 16 digit non-NIK (misalnya nomor kartu loyalitas) yang kebetulan memenuhi kode provinsi + tanggal lahir tetap terdeteksi sebagai NIK.
- **False negative nomor HP berpemisah (`pii-10`):** nomor HP dengan tanda hubung di teks bebas (`0812-3456-7890`) belum tertangkap oleh `scan_pii` (walaupun `validate_phone_id` menerimanya).
- **Ukuran sampel kecil:** interval kepercayaan 95% lebar karena dataset evaluasi sintetis hanya berisi 14 + 4 kasus.
- **Status tinjauan hukum:** katalog belum ditinjau praktisi hukum independen (`pending_external_legal_review`, dilacak di [issue #28](https://github.com/nazaa-arch/uupdp-mcp-skill/issues/28) / `v1.1.0`), dan nomor pasal pelaksana spesifik PP 33/2026 masih berstatus `pending_official_copy`.

## Pengungkapan Bantuan AI

Versi awal (`v0.1.0`) dihasilkan secara otomatis sebagai prototipe. Proses audit, penulisan ulang, pengujian, dan dokumentasi mulai `v0.2.0` dikerjakan secara bertahap dengan bantuan agen coding AI, dengan setiap rilis melalui Pull Request dan pemeriksaan CI. Lihat [docs/audit-v0.1.0.md](docs/audit-v0.1.0.md) untuk catatan audit file-per-file.

## Lisensi

MIT License — lihat [LICENSE](LICENSE).
