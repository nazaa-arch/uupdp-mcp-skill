# Contributing to uupdp-mcp-skill

Terima kasih atas minat Anda berkontribusi pada `uupdp-mcp-skill`.

## Setup Lingkungan Pengembangan

```bash
git clone https://github.com/nazaa-arch/uupdp-mcp-skill.git
cd uupdp-mcp-skill
uv sync
```

## Pemeriksaan Kualitas Wajib

Sebelum membuka Pull Request, pastikan semua pemeriksaan berikut lulus:

```bash
uv run ruff check .
uv run ruff format --check .
uv run mypy uupdp_mcp
uv run pytest --cov=uupdp_mcp --cov-fail-under=70
```

## Konvensi Commit & Rujukan Hukum

- Gunakan format [Conventional Commits](https://www.conventionalcommits.org/) (`feat`, `fix`, `docs`, `test`, `refactor`, `ci`, `build`, `chore`).
- Setiap perubahan pada katalog kontrol atau rujukan pasal UU 27/2022 / PP 33/2026 **wajib** menyertakan tautan sumber resmi (JDIH / lembaran negara / putusan MK).
- Jangan pernah menyertakan data pribadi asli (NIK/NPWP/nomor HP nyata) dalam contoh, test, atau issue; selalu gunakan data sintetis.
