# Audit Baseline v0.1.0 (`uupdp-mcp-skill`)

- **Tanggal audit:** 2026-12-20
- **Baseline commit SHA:** `7d064a37f869aca9b4f851417f7a1eb94a5d0952`
- **Tag baseline:** `v0.1.0`
- **Jumlah file diaudit:** 12

## Ringkasan Temuan

Kode awal `v0.1.0` merupakan prototipe ringan tanpa dependensi eksternal, namun memiliki beberapa ketidaksesuaian antara dokumentasi dan implementasi:

1. `README.md` mengklaim deteksi *rekening* dan *nomor kartu* serta validasi struktur kode wilayah/tanggal lahir NIK, padahal `uupdp_mcp/checker.py` hanya menggunakan regex dasar untuk NIK, NPWP, nomor HP Indonesia, dan email.
2. `uupdp_mcp/checker.py` hanya memuat 7 kontrol boolean hardcoded tanpa katalog terversi, tanpa pemetaan ke PP 33/2026, dan tanpa catatan putusan MK terkait Pasal 53 ayat (1) huruf b UU PDP.
3. Belum tersedia `pyproject.toml`, `uv.lock`, linter (`ruff`), static type checker (`mypy --strict`), maupun gerbang cakupan test di CI.
4. `CHANGELOG.md` memakai format tanggal non-ISO (`Senin, 30 November 2026`) dan mencantumkan versi `0.1.1` yang tidak memiliki tag.

## Keputusan Per File (12 File)

| No | File | Kondisi v0.1.0 | Keputusan & Rencana Tindakan |
|---|---|---|---|
| 1 | `.github/workflows/ci.yml` | Hanya menjalankan `unittest` di Python 3.11 & 3.13 dengan action tag mengambang (`@v4`, `@v5`). | **Perluas (v0.2.0):** matriks Python 3.11–3.13, `ruff`, `mypy --strict`, `pytest --cov` dengan gerbang cakupan ≥ 70%, pin semua action ke commit SHA. |
| 2 | `.gitignore` | Mengabaikan `__pycache__`, `*.py[cod]`, `.venv/`, `.env`, `*.egg-info/`, `dist/`, `build/`. | **Perluas (v0.2.0):** tambahkan `.mypy_cache/`, `.pytest_cache/`, `.ruff_cache/`, `.coverage`, `htmlcov/`, `.mutmut-cache/`. |
| 3 | `CHANGELOG.md` | Non-standard Keep a Changelog; memuat versi `0.1.1` tanpa tag dan tanggal bahasa Indonesia. | **Tulis ulang (v0.2.0):** gunakan format Keep a Changelog 1.1.0 dengan tanggal ISO (`YYYY-MM-DD`) dan satu entri per rilis bertag. |
| 4 | `LICENSE` | MIT License, Copyright (c) 2026 Muhammad Naza Firmansyah. | **Pertahankan:** lisensi MIT sudah benar, tahun dan nama pemegang hak cipta sesuai. |
| 5 | `README.md` | Mengandung klaim tak didukung kode (rekening, nomor kartu, validasi kalender NIK) dan badge `update` buatan. | **Tulis ulang (v0.2.0):** hapus klaim tanpa sumber dan badge kosong; tulis status pengembangan, quickstart teruji, keterbatasan, disclaimer bukan nasihat hukum, dan pengungkapan bantuan AI. |
| 6 | `SKILL.md` | Frontmatter valid (`name`, `description`), tetapi hanya mencantumkan 3 perintah CLI dan belum mendokumentasikan katalog/MCP tools. | **Pertahankan & perluas (v0.4.0):** validasi frontmatter sekarang, lalu perbarui instruksi agar selaras dengan katalog kontrol dan tool MCP. |
| 7 | `examples/sample_system.json` | Data contoh sintetis untuk `portal-layanan-warga` tanpa keterangan bahwa data bersifat sintetis. | **Beri label eksplisit (v0.2.0):** tambahkan penandaan bahwa berkas ini adalah contoh sintetis untuk demo/pengujian. |
| 8 | `tests/test_uupdp.py` | Hanya 3 test dasar (`scan_and_redact_pii`, `audit_uupdp`, `mcp_tools_list`); belum menguji CLI, NPWP, kasus tepi, atau error path. | **Perkuat (v0.2.0):** tulis characterization test menyeluruh untuk perilaku v0.1.0 sebelum melakukan refactor fitur di v0.3.0+. |
| 9 | `uupdp_mcp/__init__.py` | Hanya berisi docstring satu baris tanpa `__all__` atau `__version__`. | **Lengkapi (v0.2.0):** definisikan `__version__` dan `__all__` secara eksplisit. |
| 10 | `uupdp_mcp/checker.py` | 104 baris; mencampur regex PII dan 7 kontrol UU PDP hardcoded; tidak lolos `mypy --strict` / gaya `ruff`. | **Rapikan (v0.2.0), lalu refactor (v0.3.0–v0.4.0):** rapikan typing/format tanpa mengubah perilaku di v0.2.0; pindahkan kontrol ke katalog YAML (v0.3.0) dan pisahkan validator PII ke modul tersendiri (v0.4.0). |
| 11 | `uupdp_mcp/cli.py` | 45 baris; `main(argv=None)` tanpa anotasi tipe, tanpa penanganan input kosong yang jelas. | **Rapikan (v0.2.0) & perluas (v0.3.0–v0.4.0):** lengkapi anotasi tipe di v0.2.0, lalu perluas subcommand katalog & dokumentasi exit code. |
| 12 | `uupdp_mcp/mcp_server.py` | 82 baris; versi server hardcoded `"0.1.0"`, tidak menangani JSON rusak, hanya 3 tool. | **Rapikan (v0.2.0) & perluas (v0.4.0):** rapikan typing tanpa mengubah perilaku di v0.2.0; tambahkan `get_control`, `search_obligations`, `map_system_to_controls` di v0.4.0. |
