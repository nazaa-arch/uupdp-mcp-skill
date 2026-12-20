"""Core Indonesian PII detection, redaction, and UU PDP (UU No. 27/2022) compliance checker."""

import re
from dataclasses import asdict, dataclass
from typing import Any


@dataclass
class PiiFinding:
    category: str
    value: str
    start: int
    end: int
    severity: str
    reference: str


PII_PATTERNS: list[tuple[str, re.Pattern[str], str, str]] = [
    (
        "NIK",
        re.compile(
            r"\b(?:1[1-9]|21|[37][1-6]|5[1-3]|6[1-5]|[89][12])\d{4}"
            r"(?:[0-6]\d|7[01])(?:0[1-9]|1[0-2])\d{2}\d{4}\b"
        ),
        "high",
        "UU PDP Pasal 4 ayat (3) - Data Pribadi Umum / Identitas Kependudukan",
    ),
    (
        "NPWP",
        re.compile(r"\b\d{2}\.\d{3}\.\d{3}\.\d-\d{3}\.\d{3}\b"),
        "high",
        "UU PDP Pasal 4 ayat (2) - Data Keuangan Pribadi",
    ),
    (
        "PHONE_ID",
        re.compile(r"(?<!\d)(?:\+62|62|0)8[1-9][0-9]{7,10}\b"),
        "medium",
        "UU PDP Pasal 4 ayat (3) - Data Kontak Pribadi",
    ),
    (
        "EMAIL",
        re.compile(r"\b[A-Za-z0-9._%+-]+@[A-Za-z0-9.-]+\.[A-Za-z]{2,}\b"),
        "medium",
        "UU PDP Pasal 4 ayat (3) - Data Kontak Pribadi",
    ),
]


def scan_pii(text: str) -> list[dict[str, Any]]:
    """Scan text for Indonesian PII patterns."""
    findings: list[PiiFinding] = []
    for category, pattern, severity, reference in PII_PATTERNS:
        for match in pattern.finditer(text):
            findings.append(
                PiiFinding(
                    category=category,
                    value=match.group(0),
                    start=match.start(),
                    end=match.end(),
                    severity=severity,
                    reference=reference,
                )
            )
    findings.sort(key=lambda item: item.start)
    return [asdict(f) for f in findings]


def redact_pii(text: str) -> str:
    """Replace detected Indonesian PII with category tokens."""
    redacted = text
    for category, pattern, _, _ in PII_PATTERNS:
        redacted = pattern.sub(f"[REDACTED_{category}]", redacted)
    return redacted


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
        "Kebijakan masa retensi & penghapusan otomatis",
        "Pasal 43 & Pasal 44",
    ),
    (
        "encryption_at_rest",
        "Enkripsi data pribadi saat disimpan dan ditransmisikan",
        "Pasal 35",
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
        "Mekanisme akses, koreksi, dan penghapusan data oleh pengguna",
        "Pasal 6 - Pasal 13",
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
