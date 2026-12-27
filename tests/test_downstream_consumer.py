"""Integration tests simulating downstream compliance repository consumption."""

import uupdp_mcp


def test_downstream_public_api_exports() -> None:
    expected = {
        "load_catalog",
        "get_catalog_version",
        "scan_pii",
        "redact_pii",
        "validate_nik",
        "validate_npwp",
        "validate_phone_id",
        "audit_uupdp",
        "Control",
        "ControlCatalog",
        "CatalogManifest",
        "ArticleCitation",
        "Pp33Layer",
        "PiiFinding",
        "HeuristicNerBackend",
        "OnnxNerBackend",
        "TransformersNerBackend",
        "load_ner_backend",
        "score_pii_confidence",
    }
    assert expected.issubset(set(uupdp_mcp.__all__))


def test_downstream_catalog_and_pii_workflow() -> None:
    catalog = uupdp_mcp.load_catalog()
    assert uupdp_mcp.get_catalog_version() == "1.3.1"

    # Simulate dpia-ai-checklist-cli / pp33-2026-countdown-compliance-kit consumption
    ai_controls = catalog.map_system_to_controls(
        {
            "role": "pengendali",
            "automated_decision_making": True,
            "cross_border_transfer": True,
        }
    )
    control_ids = {c.id for c in ai_controls}
    assert {
        "uupdp-010-automated-decision-optout",
        "uupdp-034-dpia",
        "uupdp-056-crossborder-transfer",
    }.issubset(control_ids)

    # Simulate uupdp-dataset-prompt-scanner consumption
    sample_prompt = "Tolong cek NIK 3578011508950001 dan email user@contoh.id"
    findings = uupdp_mcp.scan_pii(sample_prompt)
    assert {f["category"] for f in findings} == {"NIK", "EMAIL"}
    redacted = uupdp_mcp.redact_pii(sample_prompt)
    assert "3578011508950001" not in redacted
    assert "user@contoh.id" not in redacted
