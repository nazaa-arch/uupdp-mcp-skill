"""Tests for the versioned UU PDP control catalog."""

import re

from uupdp_mcp.catalog import VALID_ROLES, get_catalog_version, load_catalog


def test_catalog_has_semver_manifest() -> None:
    load_catalog.cache_clear()
    catalog = load_catalog()
    assert re.match(r"^\d+\.\d+\.\d+$", get_catalog_version())
    assert catalog.manifest.catalog_version == get_catalog_version()
    assert "bukan nasihat hukum" in catalog.manifest.disclaimer.lower()


def test_catalog_loads_all_yaml_controls() -> None:
    load_catalog.cache_clear()
    catalog = load_catalog()
    assert len(catalog.controls) == 21
    ids = [c.id for c in catalog.controls]
    assert len(ids) == len(set(ids)), "Control IDs must be unique"
    for control in catalog.controls:
        assert control.id.startswith("uupdp-")
        assert control.title
        assert control.citation.law
        assert "Pasal" in control.citation.article
        assert control.citation.excerpt
        assert control.citation.source_url.startswith("https://")
        assert control.citation.verified_at
        assert control.obligation
        assert len(control.accepted_evidence) >= 2
        assert len(control.assessment_questions) >= 2
        assert set(control.roles).issubset(VALID_ROLES)


def test_get_control_by_id_and_legacy_key() -> None:
    catalog = load_catalog()
    by_id = catalog.get_control("uupdp-046-breach-notification")
    by_legacy = catalog.get_control("breach_notification_72h")
    assert by_id is not None
    assert by_id == by_legacy
    assert catalog.get_control("nonexistent-control") is None


def test_search_obligations_filters_by_query_and_role() -> None:
    catalog = load_catalog()
    breach = catalog.search_obligations("3x24")
    assert any(c.id == "uupdp-046-breach-notification" for c in breach)

    prosesor_controls = catalog.search_obligations("", role="prosesor")
    assert len(prosesor_controls) >= 5
    assert all("prosesor" in c.roles for c in prosesor_controls)


def test_map_system_to_controls_respects_profile() -> None:
    catalog = load_catalog()
    minimal = catalog.map_system_to_controls({"role": "pengendali"})
    minimal_ids = {c.id for c in minimal}
    assert "uupdp-020-lawful-basis-consent" in minimal_ids
    assert "uupdp-056-crossborder-transfer" not in minimal_ids
    assert "uupdp-010-automated-decision-optout" not in minimal_ids

    high_risk = catalog.map_system_to_controls(
        {
            "role": "pengendali",
            "cross_border_transfer": True,
            "automated_decision_making": True,
            "processes_specific_data": True,
        }
    )
    high_risk_ids = {c.id for c in high_risk}
    assert "uupdp-056-crossborder-transfer" in high_risk_ids
    assert "uupdp-010-automated-decision-optout" in high_risk_ids
    assert "uupdp-034-dpia" in high_risk_ids
    assert "uupdp-053-dpo" in high_risk_ids


def test_mk_decision_recorded_on_pasal_53_dpo() -> None:
    load_catalog.cache_clear()
    catalog = load_catalog()
    dpo = catalog.get_control("uupdp-053-dpo")
    assert dpo is not None
    assert dpo.citation.court_decision is not None
    assert "151/PUU-XXII/2024" in dpo.citation.court_decision
    assert "30 Juli 2025" in dpo.citation.court_decision

    # Post-MK decision: each criterion triggers DPO independently (alternative / OR)
    for flag in ("public_service", "large_scale_monitoring", "processes_specific_data"):
        mapped_ids = {c.id for c in catalog.map_system_to_controls({flag: True})}
        assert "uupdp-053-dpo" in mapped_ids


def test_every_control_has_pp33_2026_layer() -> None:
    load_catalog.cache_clear()
    catalog = load_catalog()
    for control in catalog.controls:
        assert control.pp33_2026 is not None
        assert control.pp33_2026.effective_date == "2027-01-16"
        assert "Pasal 184" in control.pp33_2026.administrative_fine_ref
        assert "Pasal 185" in control.pp33_2026.administrative_fine_ref
        assert control.pp33_2026.article_verification == "verified_fulltext_lnri_2026_88"
        serialized = control.to_dict()
        assert serialized["pp33_2026"]["effective_date"] == "2027-01-16"
        assert serialized["pp33_2026"]["article_verification"] == "verified_fulltext_lnri_2026_88"

    breach = catalog.get_control("uupdp-046-breach-notification")
    assert breach is not None and breach.pp33_2026 is not None
    assert breach.pp33_2026.lembaga_pdp_dependency is True


def test_legal_review_metadata_and_corrected_citations() -> None:
    load_catalog.cache_clear()
    catalog = load_catalog()
    assert catalog.manifest.review_status == "peer_reviewed_legal_background"
    assert catalog.manifest.reviewer == "Alvi Rahmawati, S.H."
    assert catalog.manifest.reviewed_at == "2026-12-24"

    dsr = catalog.get_control("uupdp-006-data-subject-rights")
    assert dsr is not None
    assert dsr.citation.article == "Pasal 5 s.d. Pasal 13"
    assert "Pasal 13" in dsr.citation.excerpt

    retention = catalog.get_control("uupdp-043-retention-deletion")
    assert retention is not None
    assert retention.citation.article == "Pasal 42 s.d. Pasal 44"
    assert "Pasal 42" in retention.citation.excerpt

    transfer = catalog.get_control("uupdp-056-crossborder-transfer")
    assert transfer is not None
    assert "berjenjang" in transfer.citation.excerpt.lower()


def test_v120_expanded_controls_and_mapping_flags() -> None:
    load_catalog.cache_clear()
    catalog = load_catalog()
    assert catalog.manifest.catalog_version == "1.3.0"

    expected_new = {
        "uupdp-016-processing-principles",
        "uupdp-022-consent-form-validity",
        "uupdp-025-children-disability-data",
        "uupdp-029-data-accuracy-verification",
        "uupdp-030-update-access-sla-3x24h",
        "uupdp-031-ropa-processing-records",
        "uupdp-036-confidentiality-supervision",
        "uupdp-040-withdrawal-halt-delay",
        "uupdp-048-corporate-action-notice",
    }
    ids = {c.id for c in catalog.controls}
    assert expected_new.issubset(ids)

    minimal_ids = {c.id for c in catalog.map_system_to_controls({"role": "pengendali"})}
    assert "uupdp-025-children-disability-data" not in minimal_ids
    assert "uupdp-048-corporate-action-notice" not in minimal_ids
    assert "uupdp-031-ropa-processing-records" in minimal_ids

    edtech_ids = {c.id for c in catalog.map_system_to_controls({"processes_children_data": True})}
    assert {"uupdp-025-children-disability-data", "uupdp-034-dpia"}.issubset(edtech_ids)

    ma_ids = {c.id for c in catalog.map_system_to_controls({"corporate_action": True})}
    assert "uupdp-048-corporate-action-notice" in ma_ids
