# uupdp-mcp-skill

[![CI](https://github.com/nazaa-arch/uupdp-mcp-skill/actions/workflows/ci.yml/badge.svg)](https://github.com/nazaa-arch/uupdp-mcp-skill/actions/workflows/ci.yml)

> **Status: Stabil (`v1.1.0`, Katalog `1.1.0`).** API publik Python, CLI, dan MCP dibekukan sesuai kebijakan Semantic Versioning di bawah. Katalog kontrol telah menjalani tinjauan sejawat berlatar hukum oleh **Alvi Rahmawati, S.H.** (Mahasiswi Magister Hukum, 24 Desember 2026 — lihat [arsip tinjauan](docs/legal-review-2026-12-24.md)).
>
> **Disclaimer bukan nasihat hukum:** Perangkat lunak dan katalog ini adalah alat bantu teknis untuk tim rekayasa dan kepatuhan, **bukan nasihat hukum**. Rujukan pasal mengacu pada teks resmi [UU No. 27 Tahun 2022 (JDIH Komdigi)](https://jdih.komdigi.go.id/produk_hukum/view/id/832/t/undangundang%2Bnomor%2B27%2Btahun%2B2022) dan [Anotasi Putusan MK No. 151/PUU-XXII/2024 (MKRI)](https://s.mkri.id/public/content/infoumum/undang/pdf/Anotasi_151_UU%20No.%2027%20thn%202022%20PDP%20-hype.pdf). Konsultasikan dengan praktisi hukum untuk penetapan kepatuhan resmi.

Katalog kontrol UU PDP (UU No. 27 Tahun 2022) dan lapisan PP No. 33 Tahun 2026 yang terversi dan bersitasi pasal, dilengkapi validator PII Indonesia (`NIK`, `NPWP`, `PHONE_ID`, `EMAIL`), diekspos sebagai paket Python, CLI (`uupdp-mcp`), MCP server (`uupdp-mcp-server`), dan Agent Skill (`SKILL.md`).

## Demo (`v1.0.0`)

![uupdp-mcp-skill v1.0.0 CLI Demo](docs/demo-v1.0.0.svg)

Dokumentasi teknis: [Arsitektur](docs/architecture.md) · [Tinjauan Hukum (`2026-12-24`)](docs/legal-review-2026-12-24.md) · [ADR 0001](docs/adr/0001-yaml-catalog-separate-semver.md) · [ADR 0002](docs/adr/0002-reusable-pii-module-and-mk-151.md) · [Konsumsi Repo Hilir](docs/downstream-usage.md) · [Mutation Testing](docs/mutation-testing-v1.0.0.md)

## Quickstart (Teruji)

Prasyarat: Python 3.11–3.13 dan [`uv`](https://docs.astral.sh/uv/).

```bash
uv sync

# 1. Katalog kontrol UU PDP & PP 33/2026
uv run uupdp-mcp catalog get uupdp-053-dpo
uv run uupdp-mcp catalog search --query "3x24" --role pengendali
uv run uupdp-mcp catalog map --profile examples/sample_system.json

# 2. Pindai dan redaksi PII Indonesia (menggunakan data sintetis)
uv run uupdp-mcp scan --text "NIK: 3578011508950001, HP: 081234567890"
uv run uupdp-mcp redact --text "Email: budi@example.id, NPWP: 12.345.678.9-012.345"

# 3. Audit metadata sistem sintetis
uv run uupdp-mcp audit --config examples/sample_system.json

# 4. Jalankan MCP server (JSON-RPC 2.0 over stdio)
uv run uupdp-mcp-server
```

## API Publik Beku (`v1.0.0`)

Simbol berikut dijamin stabil selama seri `1.x`:

- **Paket Python (`uupdp_mcp`):** `load_catalog`, `get_catalog_version`, `ControlCatalog`, `Control`, `CatalogManifest`, `ArticleCitation`, `Pp33Layer`, `scan_pii`, `redact_pii`, `validate_nik`, `validate_npwp`, `validate_phone_id`, `PiiFinding`, `PII_PATTERNS`, `VALID_PROVINCE_CODES`, `audit_uupdp`, `UUPDP_CONTROLS`, `__version__`.
- **CLI (`uupdp-mcp`):** `scan`, `redact`, `audit`, `catalog get`, `catalog search`, `catalog map`.
- **MCP Tools (`uupdp-mcp-server`):** `get_control`, `search_obligations`, `map_system_to_controls`, `scan_indonesian_pii`, `redact_indonesian_pii`, `audit_uupdp_compliance`.

## Kebijakan Semantic Versioning

Proyek ini memelihara **dua versi SemVer terpisah**:

1. **Versi paket (`pyproject.toml` / `uupdp_mcp.__version__`):**
   - `MAJOR` (`2.0.0`): perubahan breaking pada tanda tangan fungsi publik, skema input/output tool MCP, atau kontrak CLI.
   - `MINOR` (`1.x.0`): penambahan fungsi, tool MCP, atau opsi baru yang kompatibel mundur.
   - `PATCH` (`1.0.x`): perbaikan bug atau pembaruan dokumentasi tanpa mengubah kontrak publik.
2. **Versi katalog (`uupdp_mcp/catalog/manifest.yaml` / `get_catalog_version()`):**
   - `MAJOR`: perubahan skema YAML atau penghapusan/penggantian ID kontrol kanonik.
   - `MINOR`: penambahan kontrol baru, pembaruan lapisan PP 33/2026, atau penambahan rujukan putusan.
   - `PATCH`: perbaikan redaksi, kutipan, atau metadata peninjauan hukum.

## Pemeriksaan Kualitas

```bash
uv run ruff check .
uv run ruff format --check .
uv run mypy uupdp_mcp
uv run pytest --cov=uupdp_mcp --cov-fail-under=85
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
- **Status tinjauan hukum & salinan PP 33/2026:** katalog `v1.1.0` telah ditinjau oleh rekan sejawat berlatar hukum (**Alvi Rahmawati, S.H.**, Mahasiswi Magister Hukum, 24 Desember 2026; status `peer_reviewed_legal_background` — lihat [docs/legal-review-2026-12-24.md](docs/legal-review-2026-12-24.md)), namun tinjauan tersebut **bukan pendapat hukum (*legal opinion*) resmi**, dan nomor pasal pelaksana spesifik PP No. 33 Tahun 2026 masih berasal dari sumber sekunder (`pending_official_copy` terhadap salinan resmi JDIH).
- **Cakupan 12 kontrol inti:** katalog saat ini memfokuskan 12 kontrol teknis utama dan belum mencakup seluruh kewajiban UU PDP sebagai kontrol tersendiri — antara lain prinsip pemrosesan (Ps. 16), syarat bentuk persetujuan (Ps. 22), data anak & disabilitas (Ps. 25–26), akurasi data (Ps. 29), tenggat pembaruan & akses (Ps. 30 & 32), perekaman kegiatan pemrosesan/RoPA (Ps. 31), kerahasiaan & pengawasan (Ps. 36–38), penghentian pasca-penarikan persetujuan (Ps. 40–41), serta pemberitahuan aksi korporasi (Ps. 48).

## Pengungkapan Bantuan AI

Versi awal (`v0.1.0`) dihasilkan secara otomatis sebagai prototipe. Proses audit, penulisan ulang, pengujian, evaluasi, dan dokumentasi dari `v0.2.0` hingga `v1.0.0` dikerjakan secara bertahap dengan bantuan agen coding AI, dengan setiap rilis melalui Pull Request dan pemeriksaan CI. Lihat [docs/audit-v0.1.0.md](docs/audit-v0.1.0.md) untuk catatan audit file-per-file.

## Lisensi

MIT License — lihat [LICENSE](LICENSE).
