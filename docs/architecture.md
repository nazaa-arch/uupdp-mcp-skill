# Arsitektur `uupdp-mcp-skill`

## Gambaran Umum

`uupdp-mcp-skill` memisahkan **data regulasi terstruktur** (katalog kontrol YAML), **logika validasi PII Indonesia**, **pemeriksa kepatuhan**, dan **antarmuka konsumen** (Python API, CLI, MCP Server, dan Agent Skill):

```mermaid
flowchart TD
    YAML["uupdp_mcp/catalog/<br/>manifest.yaml + controls/*.yaml"] --> CAT["uupdp_mcp/catalog.py<br/>ControlCatalog & Loader"]
    PII["uupdp_mcp/pii.py + ner.py<br/>PII context-aware, adversarial, NER opsional"] --> CHK["uupdp_mcp/checker.py<br/>audit_uupdp + compat exports"]
    CAT --> API["uupdp_mcp/__init__.py<br/>Frozen Public API"]
    PII --> API
    CHK --> API
    API --> CLI["uupdp_mcp/cli.py<br/>uupdp-mcp CLI"]
    API --> MCP["uupdp_mcp/mcp_server.py<br/>JSON-RPC 2.0 over stdio"]
    API --> DOWN["Repo Kepatuhan Hilir<br/>(dpia, pp33, umkm, scanner, cyber-audit)"]
    SKILL["SKILL.md<br/>Agent Skill"] -.-> MCP
    SKILL -.-> CLI
```

## Prinsip Desain Utama

1. **Sumber kebenaran berbasis data (YAML):** Seluruh kontrol UU 27/2022 dan lapisan PP 33/2026 disimpan sebagai berkas YAML per kontrol sehingga perubahan regulasi dapat ditinjau sebagai diff teks yang bersih tanpa mengubah kode logika.
2. **Versi SemVer ganda:** Versi katalog (`manifest.yaml`) dipisahkan dari versi paket Python (`pyproject.toml`) agar pembaruan regulasi dapat dilacak secara independen oleh repo hilir.
3. **Dependensi minimal:** Runtime hanya bergantung pada `PyYAML` dan pustaka standar Python 3.11+, sehingga ringan untuk dipakai oleh agen AI dan repo hilir.
4. **Kejujuran regulasi:** Kontrol yang menunggu Peraturan Lembaga PDP ditandai secara eksplisit (`lembaga_pdp_dependency: true`), dan status verifikasi Salinan Resmi PP 33/2026 dicatat langsung pada tiap kontrol (`verified_official_copy`).
