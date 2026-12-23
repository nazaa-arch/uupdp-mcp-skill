"""UU PDP (UU No. 27/2022) compliance checker and backward-compatible PII re-exports."""

from __future__ import annotations

from typing import Any

from uupdp_mcp.pii import (
    PII_PATTERNS,
    PiiFinding,
    redact_pii,
    scan_pii,
    validate_nik,
    validate_npwp,
    validate_phone_id,
)

UUPDP_CONTROLS: list[tuple[str, str, str]] = [
    (
        "explicit_consent",
        "Persetujuan eksplisit subjek data sebelum pemrosesan",
        "Pasal 20 ayat (2) huruf a",
    ),
    (
        "purpose_limitation",
        "Tujuan pemrosesan spesifik, sah, dan transparan",
        "Pasal 27 & Pasal 28",
    ),
    (
        "retention_policy",
        "Kebijakan masa retensi serta mekanisme pengakhiran, penghapusan, atau pemusnahan "
        "(dapat otomatis)",
        "Pasal 42 - Pasal 44",
    ),
    (
        "encryption_at_rest",
        "Langkah pengamanan teknis operasional (contoh penerapan: enkripsi saat disimpan dan "
        "ditransmisikan)",
        "Pasal 35 & Pasal 39",
    ),
    (
        "breach_notification_72h",
        "Prosedur notifikasi kegagalan pelindungan data maksimal 3x24 jam",
        "Pasal 46",
    ),
    (
        "dpo_assigned",
        "Penunjukan Pejabat Pelindungan Data Pribadi (DPO) bila wajib",
        "Pasal 53",
    ),
    (
        "data_subject_rights",
        "Mekanisme pemenuhan hak informasi, akses, koreksi, penghapusan, dan portabilitas "
        "subjek data",
        "Pasal 5 - Pasal 13",
    ),
]


def audit_uupdp(metadata: dict[str, Any]) -> dict[str, Any]:
    """Audit system metadata against key UU PDP No. 27/2022 controls."""
    passed: list[dict[str, str]] = []
    failed: list[dict[str, str]] = []

    for key, desc, article in UUPDP_CONTROLS:
        if bool(metadata.get(key, False)):
            passed.append({"control": key, "description": desc, "article": article})
        else:
            failed.append({"control": key, "description": desc, "article": article})

    score = round((len(passed) / len(UUPDP_CONTROLS)) * 100, 1)
    status = "COMPLIANT" if score == 100 else ("PARTIAL" if score >= 60 else "NON_COMPLIANT")
    return {
        "system_name": metadata.get("system_name", "unnamed-system"),
        "score": score,
        "status": status,
        "passed_count": len(passed),
        "failed_count": len(failed),
        "failed_controls": failed,
    }


__all__ = [
    "PII_PATTERNS",
    "UUPDP_CONTROLS",
    "PiiFinding",
    "audit_uupdp",
    "redact_pii",
    "scan_pii",
    "validate_nik",
    "validate_npwp",
    "validate_phone_id",
]
