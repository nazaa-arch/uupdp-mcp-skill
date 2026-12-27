# Changelog

All notable changes to this project will be documented in this file.

The format is based on [Keep a Changelog](https://keepachangelog.com/en/1.1.0/),
and this project adheres to [Semantic Versioning](https://semver.org/spec/v2.0.0.html).

## [Unreleased]

## [1.2.0] - 2026-12-27

### Added
- **Multi-pola & validator PII Indonesia lanjutan (`uupdp_mcp/pii.py`):**
  - Deteksi `NIK` berpemisah (`4-4-4-4` dan `6-6-4` dengan spasi/tanda hubung/titik).
  - Deteksi `NPWP` tanda hubung/spasi, 15 digit tanpa pemisah kontekstual, 16 digit NIK-NPWP, dan 22 digit `NITKU`.
  - Deteksi `EMAIL` tersamar (`[at]`, `(at)`, fullwidth `＠`, `[dot]`, `(dot)`).
  - Kategori baru: `NO_KK` (kontekstual), `PAYMENT_CARD` (validasi Luhn + IIN dengan anti-kolisi JCB `35xx` vs NIK Jawa Timur), `BANK_ACCOUNT_ID` (kontekstual & pengecualian Virtual Account), `BPJS_ID`, dan `PASSPORT_ID`.
  - Fungsi publik baru `validate_luhn` serta opsi keyword-only backward-compatible `context_aware: bool = True` dan `require_nik_context: bool = False` pada `scan_pii`, `redact_pii`, CLI (`--no-context`, `--require-nik-context`), dan tool MCP.
- **Ekspansi katalog UU PDP `1.2.0` (12 → 21 kontrol):** menambahkan 9 kontrol yang direkomendasikan Pertanyaan 6 tinjauan 2026-12-24 (`Ps. 16`, `Ps. 22`, `Ps. 25–26`, `Ps. 29`, `Ps. 30 & 32`, `Ps. 31`, `Ps. 36–38`, `Ps. 40–41`, dan `Ps. 48`) beserta flag pemetaan baru (`processes_children_data`, `processes_disability_data`, `vulnerable_subjects`, `corporate_action`).
- **Dataset evaluasi sintetis diperluas 8.3×** (`eval/dataset.json`: 14 + 4 → **125 kasus PII + 24 skenario pemetaan katalog = 149 kasus**) lengkap dengan rincian per kategori pada `eval/run_eval.py`.

### Fixed
- **False negative nomor HP berpemisah (`pii-10`):** `PHONE_ID_PATTERN` dan `validate_phone_id` kini menangkap pemisah tanda hubung, spasi, titik, tanda kurung `(0812)`/`(+62)`, dan `+62 (0)` tanpa menangkap landline (`(021)`, `(031)`, `0274`).
- **False positive kontekstual (`pii-14`):** penekanan klausa-terbatas (`context_aware=True`) membedakan ID non-PII (`kartu loyalitas`, `order id`, `resi`, `AWB`, `invoice`, `batch/trace/request id`, `virtual account`, `no. meter`, `kode billing`) dari PII asli, serta menghindari pemotongan klausa pada singkatan umum (`no.`, `rek.`, `telp.`, `tgl.`, `jl.`, `an.`).

### Changed
- Perbarui bagian **Pengungkapan Bantuan AI** di `README.md` untuk menegaskan bahwa rilis mulai **`v1.0.0` ke atas dikerjakan sendiri oleh penulis** (sementara `v0.1.0` otomatis dan `v0.2.0`–`v0.5.0` memakai bantuan agen coding AI).

## [1.1.0] - 2026-12-24

### Added
- Arsip lengkap hasil tinjauan hukum atas 12 kontrol katalog UU PDP & lapisan PP 33/2026 oleh **Alvi Rahmawati, S.H.** (Mahasiswi Magister Hukum, 24 Desember 2026) pada `docs/legal-review-2026-12-24.md` (menutup #28).
- Atribut opsional `reviewer`, `reviewer_qualification`, dan `reviewed_at` pada `CatalogManifest` yang dibaca dari blok `legal_review` di `manifest.yaml` (kompatibel mundur penuh dengan seri `1.x`).

### Changed
- Naikkan versi katalog ke `1.1.0` (`review_status: peer_reviewed_legal_background`) dan terapkan seluruh koreksi hasil tinjauan hukum pada `uupdp-006` (`Pasal 5 s.d. Pasal 13` + Ps. 10–13), `uupdp-010` (rumusan mekanisme keberatan), `uupdp-034` (kelengkapan kriteria Pasal 34 ayat (2) + indikasi sumber sekunder PP 33/2026 Ps. 120–122), `uupdp-035` (penandaan enkripsi/RBAC/log audit sebagai contoh penerapan teknis), `uupdp-043` (`Pasal 42 s.d. Pasal 44`, pemisahan pengakhiran/penghapusan/pemusnahan, dan penghapusan klaim wajib otomatis), `uupdp-046` (penambahan Pasal 46 ayat (3) + indikasi sumber sekunder PP 33/2026 Ps. 114–119), `uupdp-056` (penegasan urutan berjenjang Pasal 56 ayat (2)–(4) + indikasi Bab V ~Ps. 160 & Ps. 165), serta penyempurnaan rumusan denda Pasal 185 PP 33/2026 (`terhadap variabel pelanggaran` jo. Pasal 57 ayat (3) UU PDP).
- Perbaiki label rujukan Pasal 4 ayat (3) pada `uupdp_mcp/pii.py` dengan menghapus istilah non-UU `"Data Kontak Pribadi"` dan menandainya secara jujur sebagai penafsiran teknis data yang dikombinasikan untuk mengidentifikasi seseorang, serta selaraskan ringkasan pasal di `uupdp_mcp/checker.py`.

## [1.0.1] - 2026-12-20

### Fixed
- Perbaiki langkah `Generate CycloneDX SBOM` di `.github/workflows/release.yml` agar memanggil `cyclonedx-py` lewat `uvx --from "cyclonedx-bom==9.0.2"` sehingga artefak wheel, sdist, SBOM CycloneDX, dan build provenance attestation terbangun dengan benar.

## [1.0.0] - 2026-12-20

### Added
- Pembekuan API publik (Python, CLI, MCP) dan kebijakan Semantic Versioning terpisah untuk paket (`1.0.0`) dan katalog (`1.0.0`) di `README.md`.
- Dokumentasi arsitektur (`docs/architecture.md`), dua ADR (`docs/adr/0001-*`, `docs/adr/0002-*`), contoh runnable yang diuji di CI (`examples/run_audit_example.py`), dan demo CLI versi rilis (`docs/demo-v1.0.0.svg`).
- Catatan *mutation testing* sampel pada `uupdp_mcp/pii.py` (`docs/mutation-testing-v1.0.0.md`: 8/10 → 10/10 mutan terbunuh setelah penguatan test).
- Rantai pasok dan rilis: workflow PyPI Trusted Publishing OIDC (`.github/workflows/release.yml`), pembuatan SBOM CycloneDX, `actions/attest-build-provenance`, `.github/dependabot.yml`, dan `.github/workflows/scorecard.yml`.

### Changed
- Gerbang cakupan test CI dinaikkan dari 70% menjadi ≥ 85% (cakupan aktual ~97%).

## [0.5.0] - 2026-12-20

### Added
- Daftar periksa peninjauan hukum (`docs/legal-review-checklist.md`) dan pencatatan jujur status `pending_external_legal_review` (issue #28 / `v1.1.0`) di `manifest.yaml` dan `catalog/CHANGELOG.md`.
- Panduan konsumsi paket untuk 5 repo kepatuhan hilir (`docs/downstream-usage.md`) dan test integrasi konsumen (`tests/test_downstream_consumer.py`).
- Harness evaluasi deterministik (`eval/run_eval.py`, `eval/dataset.json`, `eval/results.json`) dengan interval kepercayaan 95% Wilson serta ringkasan hasil dan keterbatasan di `README.md`.

## [0.4.0] - 2026-12-20

### Added
- Tool MCP baru pada `uupdp_mcp/mcp_server.py`: `get_control`, `search_obligations`, dan `map_system_to_controls`, serta penanganan error JSON-RPC `-32700` untuk input JSON rusak.
- Subcommand CLI `uupdp-mcp catalog get|search|map` dengan dokumentasi exit code.
- Modul reusable `uupdp_mcp/pii.py` untuk validasi, pemindaian, dan redaksi PII Indonesia (`validate_nik` dengan cek kode provinsi & tanggal lahir, `validate_npwp` 15/16 digit, `validate_phone_id`, `scan_pii`, `redact_pii`).

### Changed
- Perbarui `SKILL.md` dengan panduan audit sistem berbasis katalog kontrol UU PDP / PP 33/2026 dan daftar 6 tool MCP.
- `uupdp_mcp/checker.py` kini mengekspor ulang fungsi PII dari `uupdp_mcp/pii.py` untuk menjaga kompatibilitas mundur.

## [0.3.0] - 2026-12-20

### Added
- Katalog kontrol UU PDP berbasis YAML (`uupdp_mcp/catalog/controls/*.yaml`) untuk 12 kontrol inti dengan id, rujukan pasal & kutipan singkat, sumber JDIH Komdigi, kewajiban, bukti yang diterima, pertanyaan asesmen, dan peran (`pengendali`/`prosesor`).
- Versi SemVer katalog terpisah di `uupdp_mcp/catalog/manifest.yaml` (`1.0.0`) dan `uupdp_mcp/catalog/CHANGELOG.md`.
- Loader katalog bertipe di `uupdp_mcp/catalog.py` (`load_catalog`, `get_catalog_version`, `ControlCatalog`, `Control`).
- Dokumentasi dan implementasi alternatif (OR) atas Putusan MK No. 151/PUU-XXII/2024 (30 Juli 2025) pada Pasal 53 ayat (1) huruf b (`docs/mk-151-puu-xxii-2024.md`).
- Lapisan PP No. 33 Tahun 2026 (berlaku 16 Januari 2027 sesuai Pasal 225, denda administratif Pasal 185, serta penandaan ketergantungan Lembaga PDP) pada seluruh 12 kontrol.

## [0.2.0] - 2026-12-20

### Added
- Audit baseline file-per-file pada `docs/audit-v0.1.0.md`.
- Konfigurasi paket `pyproject.toml`, `uv.lock`, dan marker tipe `uupdp_mcp/py.typed`.
- Tooling pengembangan: `ruff`, `mypy --strict`, `pytest`, dan `pytest-cov`.
- Characterization test menyeluruh di `tests/test_uupdp.py` (cakupan > 95%).
- CI matriks Python 3.11–3.13 dengan gerbang cakupan ≥ 70% dan GitHub Actions yang di-pin ke commit SHA.
- Dokumen tata kelola: `SECURITY.md`, `CONTRIBUTING.md`, `CODEOWNERS`, serta template issue dan PR.

### Changed
- Rapikan gaya kode dan anotasi tipe pada `uupdp_mcp/` tanpa mengubah perilaku v0.1.0; ekspor `__version__` dan `__all__` di `uupdp_mcp/__init__.py`.
- Beri penandaan sintetis eksplisit pada `examples/sample_system.json`.
- Tulis ulang `README.md` dengan status pengembangan, quickstart teruji, keterbatasan, disclaimer bukan nasihat hukum, dan pengungkapan bantuan AI.

### Removed
- Klaim tanpa sumber di README lama (deteksi rekening, nomor kartu, validasi kalender NIK) serta badge `update` buatan.

## [0.1.0] - 2026-11-30

### Added
- Baseline awal hasil generator otomatis (`7d064a37f869aca9b4f851417f7a1eb94a5d0952`), ditandai sebagai *pre-release* sebelum peninjauan manusia.

[Unreleased]: https://github.com/nazaa-arch/uupdp-mcp-skill/compare/v1.2.0...HEAD
[1.2.0]: https://github.com/nazaa-arch/uupdp-mcp-skill/compare/v1.1.0...v1.2.0
[1.1.0]: https://github.com/nazaa-arch/uupdp-mcp-skill/compare/v1.0.1...v1.1.0
[1.0.1]: https://github.com/nazaa-arch/uupdp-mcp-skill/compare/v1.0.0...v1.0.1
[1.0.0]: https://github.com/nazaa-arch/uupdp-mcp-skill/compare/v0.5.0...v1.0.0
[0.5.0]: https://github.com/nazaa-arch/uupdp-mcp-skill/compare/v0.4.0...v0.5.0
[0.4.0]: https://github.com/nazaa-arch/uupdp-mcp-skill/compare/v0.3.0...v0.4.0
[0.3.0]: https://github.com/nazaa-arch/uupdp-mcp-skill/compare/v0.2.0...v0.3.0
[0.2.0]: https://github.com/nazaa-arch/uupdp-mcp-skill/compare/v0.1.0...v0.2.0
[0.1.0]: https://github.com/nazaa-arch/uupdp-mcp-skill/releases/tag/v0.1.0
