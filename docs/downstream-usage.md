# Panduan Konsumsi Paket untuk Repo Hilir

`uupdp-mcp-skill` dirancang sebagai sumber kebenaran katalog kontrol UU PDP (UU 27/2022) & lapisan PP 33/2026 serta validator PII Indonesia bagi lima repo kepatuhan hilir:

1. `dpia-ai-checklist-cli`
2. `pp33-2026-countdown-compliance-kit`
3. `umkm-cyber-pdp-readiness-kit`
4. `ruu-kks-uupdp-cyber-audit-cli`
5. `uupdp-dataset-prompt-scanner`

## Instalasi

Setelah rilis `v1.0.0` terbit di PyPI:

```toml
dependencies = [
  "uupdp-mcp-skill>=1.0.0,<2.0.0",
]
```

Selama pengembangan atau pinning langsung ke tag GitHub:

```toml
dependencies = [
  "uupdp-mcp-skill @ git+https://github.com/nazaa-arch/uupdp-mcp-skill.git@v1.0.0",
]
```

## Contoh Pemakaian Programatik

```python
from uupdp_mcp import (
    get_catalog_version,
    load_catalog,
    redact_pii,
    scan_pii,
    validate_nik,
)

catalog = load_catalog()
print("Catalog version:", get_catalog_version())

# Pemetaan kontrol untuk sistem AI dengan transfer lintas negara
controls = catalog.map_system_to_controls(
    {
        "role": "pengendali",
        "cross_border_transfer": True,
        "automated_decision_making": True,
        "processes_specific_data": True,
    }
)
for ctrl in controls:
    print(ctrl.id, ctrl.citation.article)

# Validasi dan redaksi PII Indonesia
assert validate_nik("3578011508950001")
findings = scan_pii("NIK 3578011508950001, HP 081234567890")
clean_text = redact_pii("NIK 3578011508950001, HP 081234567890")
```
