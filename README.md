# uupdp-mcp-skill

[![CI](https://github.com/nazaa-arch/uupdp-mcp-skill/actions/workflows/ci.yml/badge.svg)](https://github.com/nazaa-arch/uupdp-mcp-skill/actions/workflows/ci.yml)

> **Status: Stabil (`v1.2.0`, Katalog `1.2.0` — 21 Kontrol).** API publik Python, CLI, dan MCP dibekukan sesuai kebijakan Semantic Versioning di bawah. 12 kontrol inti (`v1.1.0`) telah menjalani tinjauan sejawat berlatar hukum oleh **Alvi Rahmawati, S.H.** (Mahasiswi Magister Hukum, 24 Desember 2026 — lihat [arsip tinjauan](docs/legal-review-2026-12-24.md)); 9 kontrol tambahan di `v1.2.0` melengkapi rekomendasi cakupan Pertanyaan 6 dari teks resmi UU 27/2022.
>
> **Disclaimer bukan nasihat hukum:** Perangkat lunak dan katalog ini adalah alat bantu teknis untuk tim rekayasa dan kepatuhan, **bukan nasihat hukum**. Rujukan pasal mengacu pada teks resmi [UU No. 27 Tahun 2022 (JDIH Komdigi)](https://jdih.komdigi.go.id/produk_hukum/view/id/832/t/undangundang%2Bnomor%2B27%2Btahun%2B2022) dan [Anotasi Putusan MK No. 151/PUU-XXII/2024 (MKRI)](https://s.mkri.id/public/content/infoumum/undang/pdf/Anotasi_151_UU%20No.%2027%20thn%202022%20PDP%20-hype.pdf). Konsultasikan dengan praktisi hukum untuk penetapan kepatuhan resmi.

Katalog kontrol UU PDP (UU No. 27 Tahun 2022) dan lapisan PP No. 33 Tahun 2026 yang terversi dan bersitasi pasal (**21 kontrol**), dilengkapi validator dan pemindai PII Indonesia *context-aware* (`NIK`, `NO_KK`, `NPWP`/`NITKU`, `PHONE_ID`, `EMAIL`, `PAYMENT_CARD`, `BANK_ACCOUNT_ID`, `BPJS_ID`, `PASSPORT_ID`), diekspos sebagai paket Python, CLI (`uupdp-mcp`), MCP server (`uupdp-mcp-server`), dan Agent Skill (`SKILL.md`).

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

# 2. Pindai dan redaksi PII Indonesia (menggunakan data sintetis, mendukung pemisah & filter konteks)
uv run uupdp-mcp scan --text "NIK: 3578 0115 0895 0001, HP: 0812-3456-7890"
uv run uupdp-mcp scan --text "3171011205900001" --require-nik-context
uv run uupdp-mcp redact --text "Email: budi [at] example.id, NPWP: 12-345-678-9-012-345, rek. 1234567890"

# 3. Audit metadata sistem sintetis
uv run uupdp-mcp audit --config examples/sample_system.json

# 4. Jalankan MCP server (JSON-RPC 2.0 over stdio)
uv run uupdp-mcp-server
```

## API Publik Beku (`v1.0.0`)

Simbol berikut dijamin stabil selama seri `1.x`:

- **Paket Python (`uupdp_mcp`):** `load_catalog`, `get_catalog_version`, `ControlCatalog`, `Control`, `CatalogManifest`, `ArticleCitation`, `Pp33Layer`, `scan_pii`, `redact_pii`, `validate_nik`, `validate_npwp`, `validate_phone_id`, `validate_luhn`, `PiiFinding`, `PII_PATTERNS`, `VALID_PROVINCE_CODES`, `audit_uupdp`, `UUPDP_CONTROLS`, `__version__`.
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

Evaluasi dijalankan secara deterministik lewat `uv run python eval/run_eval.py` pada dataset sintetis `eval/dataset.json` (**125 kasus PII + 24 skenario pemetaan katalog = 149 kasus**, diperluas dari 14 + 4 pada `v1.1.0`):

| Metrik | Hasil (`v1.2.0`) | Interval Kepercayaan 95% (Wilson) |
|---|---|---|
| PII Precision (TP=95, FP=1) | **98.96%** | 94.33% – 99.82% |
| PII Recall (TP=95, FN=1) | **98.96%** | 94.33% – 99.82% |
| PII F1 Score | **98.96%** | — |
| PII Exact Case Accuracy (123/125) | **98.40%** | 94.35% – 99.56% |
| Catalog Mapping Accuracy (24/24) | **100.00%** | 86.20% – 100.00% |

**Performa per kategori PII (`eval/results.json`):** `EMAIL` (11/11, F1 1.00), `NPWP`/`NITKU` (9/9, F1 1.00), `PAYMENT_CARD` (9/9, F1 1.00 — termasuk anti-kolisi JCB `3578` vs NIK Jatim), `BANK_ACCOUNT_ID` (6/6, F1 1.00), `BPJS_ID` (5/5, F1 1.00), `NO_KK` (4/4, F1 1.00), `PASSPORT_ID` (4/4, F1 1.00), `NIK` (TP=20, FP=1, F1 0.9756), `PHONE_ID` (TP=27, FN=1, F1 0.9818).

**Perbaikan dari `v1.1.0` → `v1.2.0`:**
- **False negative nomor HP berpemisah (`pii-10`) teratasi:** kini mendukung hyphen (`0812-3456-7890`), spasi, titik, tanda kurung `(0812)`/`(+62)`, dan `+62 (0)`.
- **False positive kontekstual (`pii-14`) teratasi:** mode default `context_aware=True` menekan kartu loyalitas, order ID, resi, AWB, invoice, batch/trace/request ID, SKU, token listrik, virtual account, dan kode billing dalam batas klausa (dengan opsi ketat `--require-nik-context` / `require_nik_context=True` untuk dump CSV mentah).
- **Cakupan multi-pola & katalog penuh:** menambah kategori `NO_KK`, `PAYMENT_CARD` (Luhn + anti-kolisi `35xx`), `BANK_ACCOUNT_ID`, `BPJS_ID`, `PASSPORT_ID`, NIK berpemisah, NPWP/NITKU, serta email tersamar (`[at]`/`(at)`/`＠`/`[dot]`). Katalog diperluas dari 12 → **21 kontrol** (menambah Ps. 16, 22, 25–26, 29, 30 & 32, 31, 36–38, 40–41, dan 48).

**Keterbatasan yang masih ada (jujur):**
- **Dump mentah tanpa label (`pii-124`):** deretan 16 digit acak tanpa konteks sama sekali yang kebetulan memenuhi kode provinsi & tanggal lahir tetap terdeteksi sebagai NIK pada mode default (`require_nik_context=False`). Aktifkan `--require-nik-context` untuk menekan kasus ini.
- **Nomor dieja dalam kata (`pii-123`) & NER bebas:** pemindai deterministik berbasis regex + checksum belum menangkap nomor yang dieja (*"kosong delapan satu dua..."*) atau nama lengkap/alamat tanpa model NER.
- **Dataset sintetis:** meski diperluas ke 149 kasus, seluruh sampel masih sintetis dan belum mencakup dokumen PDF/OCR dunia nyata.
- **Status tinjauan hukum & salinan PP 33/2026:** 12 kontrol inti (`v1.1.0`) telah ditinjau oleh rekan sejawat berlatar hukum (**Alvi Rahmawati, S.H.**, Mahasiswi Magister Hukum, 24 Desember 2026; status `peer_reviewed_legal_background` — bukan pendapat hukum resmi). 9 kontrol tambahan di `v1.2.0` disusun mandiri berdasarkan teks resmi UU 27/2022, dan nomor pasal pelaksana spesifik PP No. 33 Tahun 2026 masih `pending_official_copy` terhadap salinan resmi JDIH.

## Pengungkapan Bantuan AI

Versi awal (`v0.1.0`) dihasilkan secara otomatis sebagai prototipe. Proses audit, penulisan ulang, pengujian, evaluasi, dan dokumentasi dari `v0.2.0` hingga `v0.5.0` dikerjakan dengan bantuan agen coding AI. Mulai dari **`v1.0.0` ke atas (`v1.0.0`, `v1.0.1`, `v1.1.0`, `v1.2.0`, dan seterusnya)**, pengembangan, integrasi hasil tinjauan hukum, ekspansi katalog kontrol, penyempurnaan pemindai PII, perluasan dataset evaluasi, pengujian, serta pemeliharaan repositori **dikerjakan sendiri oleh penulis** melalui Pull Request dan pemeriksaan CI. Lihat [docs/audit-v0.1.0.md](docs/audit-v0.1.0.md) untuk catatan audit baseline awal.

## Lisensi

MIT License — lihat [LICENSE](LICENSE).
