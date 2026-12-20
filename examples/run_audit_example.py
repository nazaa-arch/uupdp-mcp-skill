"""Runnable end-to-end example executed in CI using synthetic data."""

from __future__ import annotations

import json
from pathlib import Path

from uupdp_mcp import (
    audit_uupdp,
    get_catalog_version,
    load_catalog,
    redact_pii,
    scan_pii,
)


def main() -> None:
    catalog = load_catalog()
    sample_path = Path(__file__).resolve().parent / "sample_system.json"
    metadata = json.loads(sample_path.read_text(encoding="utf-8"))

    audit_result = audit_uupdp(metadata)
    mapped_controls = catalog.map_system_to_controls(
        {
            "role": "pengendali",
            "automated_decision_making": True,
            "cross_border_transfer": True,
        }
    )

    synthetic_log = "Permintaan dari NIK 3578011508950001, HP 081234567890, email budi@example.id"
    findings = scan_pii(synthetic_log)
    redacted = redact_pii(synthetic_log)

    assert audit_result["system_name"] == "portal-layanan-warga"
    assert len(mapped_controls) >= 10
    assert len(findings) == 3
    assert "3578011508950001" not in redacted

    print(
        json.dumps(
            {
                "catalog_version": get_catalog_version(),
                "audit_status": audit_result["status"],
                "mapped_control_count": len(mapped_controls),
                "pii_findings_count": len(findings),
                "redacted_preview": redacted,
            },
            indent=2,
            ensure_ascii=False,
        )
    )


if __name__ == "__main__":
    main()
