# uupdp-mcp-skill

[![CI](https://github.com/nazaa-arch/uupdp-mcp-skill/actions/workflows/ci.yml/badge.svg)](https://github.com/nazaa-arch/uupdp-mcp-skill/actions/workflows/ci.yml)

> **Status: Stabil (`v1.3.1`, Katalog `1.3.1` — 21 Kontrol `verified_official_copy` PP 33/2026).** API publik Python, CLI, dan MCP dibekukan sesuai kebijakan Semantic Versioning di bawah. 12 kontrol inti (`v1.1.0`) telah menjalani tinjauan sejawat berlatar hukum oleh **Alvi Rahmawati, S.H.** (Mahasiswi Magister Hukum, 24 Desember 2026 — lihat [arsip tinjauan](docs/legal-review-2026-12-24.md)); seluruh **21 kontrol** pada Katalog `1.3.1` telah diverifikasi langsung terhadap **Salinan Resmi Kemensetneg RI 172 halaman PP No. 33 Tahun 2026** (`SK No 291638 A`–`291852 A`; **LNRI Tahun 2026 Nomor 88, TLNRI Nomor 7190**; 12 Bab, 225 Pasal; SHA-256 `314ab05b0657f638303a28cf62d606d669d805f58455e904061e8aacb5a86824`).
>
> **Disclaimer bukan nasihat hukum:** Perangkat lunak dan katalog ini adalah alat bantu teknis untuk tim rekayasa dan kepatuhan, **bukan nasihat hukum**. Rujukan pasal mengacu pada teks resmi [UU No. 27 Tahun 2022 (JDIH Komdigi)](https://jdih.komdigi.go.id/produk_hukum/view/id/832/t/undangundang%2Bnomor%2B27%2Btahun%2B2022), [Anotasi Putusan MK No. 151/PUU-XXII/2024 (MKRI)](https://s.mkri.id/public/content/infoumum/undang/pdf/Anotasi_151_UU%20No.%2027%20thn%202022%20PDP%20-hype.pdf), dan pemetaan PP No. 33 Tahun 2026 ([docs/pp-33-2026-mapping.md](docs/pp-33-2026-mapping.md)). Konsultasikan dengan praktisi hukum untuk penetapan kepatuhan resmi.

Katalog kontrol UU PDP (UU No. 27 Tahun 2022) dan lapisan PP No. 33 Tahun 2026 yang terversi dan bersitasi pasal (**21 kontrol**), dilengkapi validator dan pemindai PII Indonesia *context-aware* (`NIK`, `NO_KK`, `NPWP`/`NITKU`, `PHONE_ID` termasuk berpemisah & dieja, `EMAIL` standar & tersamar, `PAYMENT_CARD`, `BANK_ACCOUNT_ID`, `BPJS_ID`, `PASSPORT_ID`), normalisasi adversarial (*zero-width* & *fullwidth digits*), skor kepercayaan (*confidence scoring*), serta dukungan opsional NER hibrida (`PERSON_ID`, `ADDRESS_ID`), diekspos sebagai paket Python, CLI (`uupdp-mcp`), MCP server (`uupdp-mcp-server`), dan Agent Skill (`SKILL.md`).

## Demo (`v1.0.0`)

![uupdp-mcp-skill v1.0.0 CLI Demo](docs/demo-v1.0.0.svg)

Dokumentasi teknis: [Arsitektur](docs/architecture.md) · [Pemetaan PP 33/2026](docs/pp-33-2026-mapping.md) · [Tinjauan Hukum (`2026-12-24`)](docs/legal-review-2026-12-24.md) · [ADR 0001](docs/adr/0001-yaml-catalog-separate-semver.md) · [ADR 0002](docs/adr/0002-reusable-pii-module-and-mk-151.md) · [Konsumsi Repo Hilir](docs/downstream-usage.md) · [Mutation Testing](docs/mutation-testing-v1.0.0.md)

## Instalasi

Dependensi inti tetap ringan dan **nol-ML** (`PyYAML>=6.0.2,<7.0`). Untuk deteksi entitas bebas berbasis model ML/NER, tersedia ekstra opsional:

```bash
# Inti (zero-ML, termasuk HeuristicNerBackend)
pip install uupdp-mcp-skill

# Opsional: backend ONNX Runtime + Tokenizers
pip install "uupdp-mcp-skill[ml]"

# Opsional: backend HuggingFace Transformers
pip install "uupdp-mcp-skill[transformers]"
```

## Quickstart (Teruji)

Prasyarat: Python 3.11–3.13 dan [`uv`](https://docs.astral.sh/uv/).

```bash
uv sync

# 1. Katalog kontrol UU PDP & PP 33/2026 (21 kontrol terverifikasi)
uv run uupdp-mcp catalog get uupdp-053-dpo
uv run uupdp-mcp catalog search --query "3x24" --role pengendali
uv run uupdp-mcp catalog map --profile examples/sample_system.json

# 2. Pindai dan redaksi PII Indonesia (data sintetis: pemisah, dieja, adversarial, skor keyakinan)
uv run uupdp-mcp scan --text "NIK: 3578 0115 0895 0001, HP: 0812-3456-7890"
uv run uupdp-mcp scan --text "3171011205900001" --min-confidence 0.75 --include-confidence
uv run uupdp-mcp scan --text "Bapak Budi Santoso tinggal di Jl. Sudirman No. 12, RT 01/RW 02" --ner
uv run uupdp-mcp redact --text "HP kosong delapan satu dua tiga empat lima enam tujuh delapan sembilan nol"

# 3. Audit metadata sistem sintetis
uv run uupdp-mcp audit --config examples/sample_system.json

# 4. Jalankan MCP server (JSON-RPC 2.0 over stdio)
uv run uupdp-mcp-server
```

## Cakupan 21 Kontrol (`UU 27/2022` ↔ `PP 33/2026`)

Seluruh 21 kontrol pada Katalog `1.3.1` berstatus **`article_verification: verified_official_copy`** (dicocokkan dengan Salinan Resmi Kemensetneg RI 172 halaman & [ringkasan datahukum.com](https://www.datahukum.com/peraturan/PP_33_Tahun_2026.html)) dengan sanksi administratif **Bab IX Pasal 184 ayat (1)–(2) huruf d & Pasal 185 ayat (1)–(3) jo. Pasal 57 ayat (3) UU PDP** (denda paling tinggi 2% pendapatan/penerimaan tahunan terhadap variabel pelanggaran; dapat ditetapkan Rp0,00/0% dengan pertimbangan tertentu). Daftar lengkap **9 SLA `3 x 24 jam`**, definisi **`Hari` = hari kerja**, dan predikat sanksi tiap kontrol tersedia di [docs/pp-33-2026-mapping.md](docs/pp-33-2026-mapping.md).

| Control ID | UU 27/2022 | PP 33/2026 (`verified_official_copy`) | Tergantung Lembaga PDP |
| --- | --- | --- | :---: |
| `uupdp-004-data-classification` | Ps. 4 ayat (1)–(3) | Bab II Ps. 5, 6(1)–(4), 7(1)–(4) | Tidak |
| `uupdp-006-data-subject-rights` | Ps. 5–13 | Bab IV Ps. 20–27, 61–66, 70–73, 76–89, 90–104, 105–110, 111–113 | Ya |
| `uupdp-010-automated-decision-optout` | Ps. 10 | Bab IV Bag. XII Ps. 93–96 | Ya |
| `uupdp-016-processing-principles` | Ps. 16 ayat (1)–(2) | Bab III Ps. 8–9, 17–19 (visual/CCTV) jo. Bab IV Ps. 138, 141 | Tidak |
| `uupdp-020-lawful-basis-consent` | Ps. 20–21 | Bab IV Bag. II Ps. 30–57 (Par. 1–7 lengkap) | Tidak |
| `uupdp-022-consent-form-validity` | Ps. 22 ayat (1)–(5) | Bab IV Bag. II Par. 2 Ps. 32–37 jo. Ps. 44, 65 | Tidak |
| `uupdp-025-children-disability-data` | Ps. 25–26 | Bab IV Bag. II Par. 2 Ps. 38(1)–(8), 39(1)–(6) jo. Ps. 23, 41(2) | Tidak |
| `uupdp-027-purpose-limitation` | Ps. 27–28 | Bab IV Bag. III Ps. 58–60, Bag. IV Ps. 61–66, Bag. V Ps. 67–68 | Tidak |
| `uupdp-029-data-accuracy-verification` | Ps. 29 ayat (1)–(2) | Bab IV Bag. VI Ps. 69(1)–(9) jo. Ps. 140 | Tidak |
| `uupdp-030-update-access-sla-3x24h` | Ps. 30 & Ps. 32 | Bab IV Bag. VII Ps. 70–73 (`71(1)`) & Bag. IX Ps. 76–78 (`77(1)`, `78(2)`) jo. Ps. 22, 148–154 | Tidak |
| `uupdp-031-ropa-processing-records` | Ps. 31 jo. Ps. 51(2) | Bab IV Bag. VIII Ps. 74(1)–(10) jo. Ps. 138(2)(b), 140, 141(2)(a) | Tidak |
| `uupdp-034-dpia` | Ps. 34 ayat (1)–(2) | Bab IV Bag. XVII Ps. 120–122 jo. Ps. 131(4) | Ya |
| `uupdp-035-security-encryption` | Ps. 35 & Ps. 39 | Bab IV Bag. XVIII Ps. 123(1)–(7), 124, 130 jo. Ps. 140 | Tidak |
| `uupdp-036-confidentiality-supervision` | Ps. 36–38 jo. Ps. 51(2) | Bab IV Bag. XVIII Ps. 125, 126–128, 129 jo. Ps. 140 | Tidak |
| `uupdp-040-withdrawal-halt-delay` | Ps. 40–41 | Bab IV Bag. XI Ps. 90–92 (`92(2)`) & Bag. XIII Ps. 97–104 (`99(1)`, `100(2)`, `103(2)`) | Tidak |
| `uupdp-043-retention-deletion` | Ps. 42–44 | Bab IV Ps. 75 & Bag. X Ps. 79–89 (`82(4)` backup, `87(5)` 3×24j, `88` Prosesor) | Ya |
| `uupdp-046-breach-notification` | Ps. 46 ayat (1)–(3) | Bab IV Bag. XVI Ps. 114–119 (`114(1)` 3×24j, `114(2)` titik mulai, `118` Prosesor) | Ya |
| `uupdp-048-corporate-action-notice` | Ps. 48 ayat (1)–(3) | Bab IV Bag. XIX Ps. 131–137 (`131(4)`, `131(6)`, `133`, `134`, `132`/`136`) | Tidak |
| `uupdp-051-processor-governance` | Ps. 51 | Bab III Bag. III Ps. 10–16 (`14` 11 klausul, `15(2)`) & Bab IV Bag. XXI Ps. 139–141 | Tidak |
| `uupdp-053-dpo` | Ps. 53 (MK 151/PUU-XXII/2024) | Bab I Ps. 1 angka 25 & Bab IV Bag. XXII Ps. 142–147 (`142(1)(b)` `"dan/atau"`) | Ya |
| `uupdp-056-crossborder-transfer` | Ps. 56 ayat (1)–(4) | Bab V Ps. 160–174 (`161–164`, `165` berjenjang, `167–172`, `173(2)`) | Ya |

## API Publik Beku (`v1.x`)

Simbol berikut dijamin stabil selama seri `1.x` (default skema `PiiFinding` tetap 6 kunci; kunci `confidence` hanya ditambahkan bila `include_confidence=True`):

- **Paket Python (`uupdp_mcp`):** `load_catalog`, `get_catalog_version`, `ControlCatalog`, `Control`, `CatalogManifest`, `ArticleCitation`, `Pp33Layer`, `scan_pii`, `redact_pii`, `score_pii_confidence`, `validate_nik`, `validate_npwp`, `validate_phone_id`, `validate_luhn`, `PiiFinding`, `PII_PATTERNS`, `VALID_PROVINCE_CODES`, `HeuristicNerBackend`, `OnnxNerBackend`, `TransformersNerBackend`, `NerBackend`, `NerSpan`, `load_ner_backend`, `audit_uupdp`, `UUPDP_CONTROLS`, `__version__`.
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

Evaluasi dijalankan secara deterministik lewat `uv run python eval/run_eval.py` pada dataset sintetis `eval/dataset.json` (**240 kasus PII + 30 skenario pemetaan katalog = 270 kasus**, diperluas dari 125 + 24 pada `v1.2.0` dan 14 + 4 pada `v1.1.0`):

| Mode / Metrik | Hasil (`v1.3.0`) | Interval Kepercayaan 95% (Wilson) |
| --- | --- | --- |
| **Default** (`min_confidence=0.0`) — Precision (TP=178, FP=1) | **99.44%** | 96.90% – 99.90% |
| **Default** (`min_confidence=0.0`) — Recall (TP=178, FN=0) | **100.00%** | 97.89% – 100.00% |
| **Default** — F1 Score | **99.72%** | — |
| **Default** — Exact Case Accuracy (239/240) | **99.58%** | 97.68% – 99.93% |
| **High-Precision** (`min_confidence=0.75`) — Precision (TP=175, FP=0) | **100.00%** | 97.85% – 100.00% |
| **High-Precision** (`min_confidence=0.75`) — Recall (TP=175, FN=3) | **98.31%** | 95.16% – 99.43% |
| **High-Precision** — F1 Score | **99.15%** | — |
| **High-Precision** — Exact Case Accuracy (238/240) | **99.17%** | 97.01% – 99.77% |
| **Catalog Mapping Accuracy** (30/30) | **100.00%** | 88.65% – 100.00% |

**Performa per kategori PII (mode default, `eval/results.json`):** `BANK_ACCOUNT_ID` (10/10, F1 1.00), `BPJS_ID` (7/7, F1 1.00), `EMAIL` (18/18, F1 1.00), `NO_KK` (6/6, F1 1.00), `NPWP`/`NITKU` (13/13, F1 1.00), `PASSPORT_ID` (6/6, F1 1.00), `PAYMENT_CARD` (13/13, F1 1.00 — termasuk anti-kolisi JCB `3578` vs NIK Jatim), `PHONE_ID` (53/53, F1 1.00 — termasuk nomor dieja, zero-width, dan fullwidth), `NIK` (TP=52, FP=1, F1 0.9905).

**Peningkatan utama `v1.2.0` → `v1.3.0`:**
- **Normalisasi adversarial & nomor HP dieja:** membersihkan karakter *zero-width* (`\u200b`/`\u200c`/`\u200d`/`\ufeff`/`\u00ad`) dan *fullwidth digits* (`０`–`９`) sambil menjaga indeks `[start, end)` asli, serta mendeteksi nomor HP dieja dalam Bahasa Indonesia (*"kosong delapan satu dua..."*, *"plus enam dua..."*) sembari menolak frasa nominal rupiah.
- **Penekanan dokumen publik/admin & *confidence scoring*:** memperluas daftar konteks negatif untuk `DIPA`, `RKA-KL`, `RUP`, `MAK`, `Satker`, `BMN`, `NUP`, `NIB`, `NIP`, `NPSN`, `KBLI`, `No. Surat`, `SK`, `Putusan`, `Perkara`, `SPK`, `Kontrak`, `Sertifikat`, `Akta`, serta kunci JSON `snake_case` (`trace_id`, `order_id`, dll.). Ditambahkan `score_pii_confidence` + opsi `include_confidence` dan `min_confidence`.
- **NER hibrida opsional (`uupdp_mcp/ner.py`):** `HeuristicNerBackend` (nol-dependensi) untuk `PERSON_ID` & `ADDRESS_ID`, plus `OnnxNerBackend` (`[ml]`) dan `TransformersNerBackend` (`[transformers]`).
- **Verifikasi resmi PP No. 33 Tahun 2026 (`v1.3.1`):** seluruh 21 kontrol kini berstatus **`verified_official_copy`** berdasarkan Salinan Resmi Kemensetneg RI 172 halaman (`SK No 291638 A`–`291852 A`; `LNRI Tahun 2026 Nomor 88, TLNRI Nomor 7190`; 12 Bab, 225 Pasal).

**Keterbatasan yang masih ada (jujur):**
- **Dump CSV mentah tanpa label (`pii-124`):** deretan 16 digit acak tanpa label yang kebetulan cocok dengan kode provinsi & tanggal lahir tetap terdeteksi pada mode default (skor `0.62`). Gunakan `--min-confidence 0.75` atau `--require-nik-context` untuk presisi 100%.
- **Dataset sintetis:** meski diperluas ke 270 kasus, seluruh sampel masih sintetis dan belum mencakup dokumen PDF/OCR dunia nyata atau bahasa daerah.
- **Status tinjauan hukum:** 12 kontrol inti (`v1.1.0`) telah ditinjau oleh rekan sejawat berlatar hukum (**Alvi Rahmawati, S.H.**, Mahasiswi Magister Hukum, 24 Desember 2026; status `peer_reviewed_legal_background` — bukan pendapat hukum resmi). Pemetaan 9 kontrol tambahan (`v1.2.0`) dan verifikasi pasal pelaksana PP 33/2026 (`v1.3.1`) dicocokkan langsung dari teks resmi UU 27/2022 dan Salinan Resmi Kemensetneg RI PP 33/2026 (`LNRI 2026 No. 88, TLNRI No. 7190`).

## Pengungkapan Bantuan AI

Versi awal (`v0.1.0`) dihasilkan secara otomatis sebagai prototipe. Proses audit, penulisan ulang, pengujian, evaluasi, dan dokumentasi dari `v0.2.0` hingga `v0.5.0` dikerjakan dengan bantuan agen coding AI. Mulai dari **`v1.0.0` ke atas (`v1.0.0`, `v1.0.1`, `v1.1.0`, `v1.2.0`, `v1.3.0`, `v1.3.1`, dan seterusnya)**, pengembangan, integrasi hasil tinjauan hukum, ekspansi katalog kontrol, penyempurnaan pemindai PII, pemetaan & verifikasi Salinan Resmi PP 33/2026, perluasan dataset evaluasi, pengujian, serta pemeliharaan repositori **dikerjakan sendiri oleh penulis** melalui Pull Request dan pemeriksaan CI. Lihat [docs/audit-v0.1.0.md](docs/audit-v0.1.0.md) untuk catatan audit baseline awal.

## Lisensi

MIT License — lihat [LICENSE](LICENSE).
