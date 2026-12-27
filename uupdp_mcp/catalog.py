"""Versioned UU PDP (UU No. 27/2022) & PP 33/2026 control catalog loader."""

from __future__ import annotations

from dataclasses import dataclass, field
from functools import lru_cache
from importlib.resources import files
from pathlib import Path
from typing import Any

import yaml

VALID_ROLES = frozenset({"pengendali", "prosesor"})


@dataclass(frozen=True)
class ArticleCitation:
    """Legal article reference with short excerpt and official source."""

    law: str
    article: str
    excerpt: str
    source_url: str = ""
    verified_at: str = ""
    court_decision: str | None = None


@dataclass(frozen=True)
class Pp33Layer:
    """Implementing regulation layer for PP No. 33 Tahun 2026."""

    effective_date: str
    implementing_articles: str
    administrative_fine_ref: str
    lembaga_pdp_dependency: bool
    article_verification: str
    notes: str


@dataclass(frozen=True)
class Control:
    """Single UU PDP compliance control entry."""

    id: str
    title: str
    citation: ArticleCitation
    obligation: str
    accepted_evidence: tuple[str, ...]
    assessment_questions: tuple[str, ...]
    roles: tuple[str, ...]
    tags: tuple[str, ...] = ()
    legacy_key: str | None = None
    pp33_2026: Pp33Layer | None = None

    def to_dict(self) -> dict[str, Any]:
        """Serialize control into a JSON-compatible dictionary."""
        data: dict[str, Any] = {
            "id": self.id,
            "title": self.title,
            "citation": {
                "law": self.citation.law,
                "article": self.citation.article,
                "excerpt": self.citation.excerpt,
                "source_url": self.citation.source_url,
                "verified_at": self.citation.verified_at,
                "court_decision": self.citation.court_decision,
            },
            "obligation": self.obligation,
            "accepted_evidence": list(self.accepted_evidence),
            "assessment_questions": list(self.assessment_questions),
            "roles": list(self.roles),
            "tags": list(self.tags),
            "legacy_key": self.legacy_key,
        }
        if self.pp33_2026 is not None:
            data["pp33_2026"] = {
                "effective_date": self.pp33_2026.effective_date,
                "implementing_articles": self.pp33_2026.implementing_articles,
                "administrative_fine_ref": self.pp33_2026.administrative_fine_ref,
                "lembaga_pdp_dependency": self.pp33_2026.lembaga_pdp_dependency,
                "article_verification": self.pp33_2026.article_verification,
                "notes": self.pp33_2026.notes,
            }
        return data


@dataclass(frozen=True)
class CatalogManifest:
    """Semver metadata for the control catalog."""

    catalog_version: str
    schema_version: str
    law_reference: str
    disclaimer: str
    review_status: str = "pending_external_legal_review"
    effective_dates: dict[str, str] = field(default_factory=dict)
    reviewer: str | None = None
    reviewer_qualification: str | None = None
    reviewed_at: str | None = None


@dataclass(frozen=True)
class ControlCatalog:
    """Loaded collection of UU PDP controls and catalog metadata."""

    manifest: CatalogManifest
    controls: tuple[Control, ...]

    def get_control(self, control_id: str) -> Control | None:
        """Look up a control by canonical ID or legacy key."""
        needle = control_id.strip().lower()
        for control in self.controls:
            if control.id.lower() == needle or (
                control.legacy_key is not None and control.legacy_key.lower() == needle
            ):
                return control
        return None

    def search_obligations(
        self,
        query: str,
        *,
        role: str | None = None,
    ) -> list[Control]:
        """Search controls by keyword across title, article, obligation, tags, and questions."""
        q = query.strip().lower()
        role_filter = role.strip().lower() if role else None
        results: list[Control] = []
        for control in self.controls:
            if role_filter and role_filter not in control.roles:
                continue
            haystack = " ".join(
                [
                    control.id,
                    control.title,
                    control.citation.article,
                    control.citation.excerpt,
                    control.obligation,
                    " ".join(control.tags),
                    " ".join(control.assessment_questions),
                    control.pp33_2026.notes if control.pp33_2026 else "",
                ]
            ).lower()
            if not q or q in haystack:
                results.append(control)
        return results

    def map_system_to_controls(self, profile: dict[str, Any]) -> list[Control]:
        """Map a system profile dictionary to applicable UU PDP controls."""
        role = str(profile.get("role", "pengendali")).strip().lower()
        selected: list[Control] = []
        for control in self.controls:
            if role in VALID_ROLES and role not in control.roles:
                continue
            if control.id == "uupdp-056-crossborder-transfer" and not bool(
                profile.get("cross_border_transfer", False)
            ):
                continue
            if control.id == "uupdp-010-automated-decision-optout" and not bool(
                profile.get("automated_decision_making", False)
            ):
                continue
            if control.id == "uupdp-025-children-disability-data" and not (
                bool(profile.get("processes_children_data", False))
                or bool(profile.get("processes_disability_data", False))
                or bool(profile.get("vulnerable_subjects", False))
            ):
                continue
            if control.id == "uupdp-034-dpia" and not (
                bool(profile.get("high_risk_processing", False))
                or bool(profile.get("processes_specific_data", False))
                or bool(profile.get("automated_decision_making", False))
                or bool(profile.get("large_scale_monitoring", False))
                or bool(profile.get("processes_children_data", False))
            ):
                continue
            if control.id == "uupdp-048-corporate-action-notice" and not bool(
                profile.get("corporate_action", False)
            ):
                continue
            if control.id == "uupdp-053-dpo" and not (
                bool(profile.get("public_service", False))
                or bool(profile.get("large_scale_monitoring", False))
                or bool(profile.get("processes_specific_data", False))
                or bool(profile.get("dpo_applicable", False))
            ):
                continue
            selected.append(control)
        return selected


def _parse_control(raw: dict[str, Any]) -> Control:
    cit_raw = raw["citation"]
    citation = ArticleCitation(
        law=str(cit_raw["law"]),
        article=str(cit_raw["article"]),
        excerpt=str(cit_raw["excerpt"]),
        source_url=str(cit_raw.get("source_url", "")),
        verified_at=str(cit_raw.get("verified_at", "")),
        court_decision=(
            str(cit_raw["court_decision"]) if cit_raw.get("court_decision") is not None else None
        ),
    )

    roles = tuple(str(r).strip().lower() for r in raw["roles"])
    invalid_roles = set(roles) - VALID_ROLES
    if invalid_roles:
        raise ValueError(f"Invalid roles {invalid_roles} in control {raw['id']}")

    pp33_layer: Pp33Layer | None = None
    if "pp33_2026" in raw and raw["pp33_2026"] is not None:
        pp_raw = raw["pp33_2026"]
        pp33_layer = Pp33Layer(
            effective_date=str(pp_raw["effective_date"]),
            implementing_articles=str(pp_raw["implementing_articles"]),
            administrative_fine_ref=str(pp_raw["administrative_fine_ref"]),
            lembaga_pdp_dependency=bool(pp_raw["lembaga_pdp_dependency"]),
            article_verification=str(pp_raw["article_verification"]),
            notes=str(pp_raw["notes"]),
        )

    return Control(
        id=str(raw["id"]),
        title=str(raw["title"]),
        citation=citation,
        obligation=str(raw["obligation"]),
        accepted_evidence=tuple(str(item) for item in raw["accepted_evidence"]),
        assessment_questions=tuple(str(item) for item in raw["assessment_questions"]),
        roles=roles,
        tags=tuple(str(t) for t in raw.get("tags", [])),
        legacy_key=str(raw["legacy_key"]) if raw.get("legacy_key") is not None else None,
        pp33_2026=pp33_layer,
    )


def _catalog_root() -> Path:
    return Path(str(files("uupdp_mcp").joinpath("catalog")))


@lru_cache(maxsize=1)
def load_catalog() -> ControlCatalog:
    """Load the bundled UU PDP control catalog from YAML files."""
    root = _catalog_root()
    manifest_path = root / "manifest.yaml"
    if manifest_path.exists():
        m_raw = yaml.safe_load(manifest_path.read_text(encoding="utf-8"))
        lr_raw = dict(m_raw.get("legal_review") or {})
        manifest = CatalogManifest(
            catalog_version=str(m_raw["catalog_version"]),
            schema_version=str(m_raw["schema_version"]),
            law_reference=str(m_raw["law_reference"]),
            disclaimer=str(m_raw["disclaimer"]),
            review_status=str(m_raw.get("review_status", "pending_external_legal_review")),
            effective_dates={
                str(k): str(v) for k, v in dict(m_raw.get("effective_dates", {})).items()
            },
            reviewer=str(lr_raw["reviewer"]) if lr_raw.get("reviewer") else None,
            reviewer_qualification=(
                str(lr_raw["reviewer_qualification"])
                if lr_raw.get("reviewer_qualification")
                else None
            ),
            reviewed_at=str(lr_raw["reviewed_at"]) if lr_raw.get("reviewed_at") else None,
        )
    else:
        manifest = CatalogManifest(
            catalog_version="0.0.0-dev",
            schema_version="1.0.0",
            law_reference="UU No. 27 Tahun 2022 tentang Pelindungan Data Pribadi",
            disclaimer="Alat bantu teknis, bukan nasihat hukum.",
        )

    controls_dir = root / "controls"
    controls: list[Control] = []
    for path in sorted(controls_dir.glob("*.yaml")):
        raw = yaml.safe_load(path.read_text(encoding="utf-8"))
        controls.append(_parse_control(raw))

    return ControlCatalog(manifest=manifest, controls=tuple(controls))


def get_catalog_version() -> str:
    """Return the semver version string of the bundled control catalog."""
    return load_catalog().manifest.catalog_version
