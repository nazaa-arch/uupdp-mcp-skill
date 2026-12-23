"""Reusable Indonesian PII validators, scanner, and redactor.

Designed to be imported directly by downstream compliance repositories
(e.g., dataset/prompt scanners, DPIA kits, and incident trackers).
"""

from __future__ import annotations

import calendar
import re
from dataclasses import asdict, dataclass
from typing import Any

# Official 2-digit Kemendagri province codes (including Papua expansion provinces 93-96).
VALID_PROVINCE_CODES: frozenset[str] = frozenset(
    {
        "11",
        "12",
        "13",
        "14",
        "15",
        "16",
        "17",
        "18",
        "19",
        "21",
        "31",
        "32",
        "33",
        "34",
        "35",
        "36",
        "51",
        "52",
        "53",
        "61",
        "62",
        "63",
        "64",
        "65",
        "71",
        "72",
        "73",
        "74",
        "75",
        "76",
        "81",
        "82",
        "91",
        "92",
        "93",
        "94",
        "95",
        "96",
    }
)


@dataclass(frozen=True)
class PiiFinding:
    """Single Indonesian PII detection result."""

    category: str
    value: str
    start: int
    end: int
    severity: str
    reference: str


NIK_CANDIDATE_PATTERN: re.Pattern[str] = re.compile(r"\b\d{16}\b")
NPWP_FORMATTED_PATTERN: re.Pattern[str] = re.compile(r"\b\d{2}\.\d{3}\.\d{3}\.\d-\d{3}\.\d{3}\b")
PHONE_ID_PATTERN: re.Pattern[str] = re.compile(r"(?<!\d)(?:\+62|62|0)8[1-9][0-9]{7,10}\b")
EMAIL_PATTERN: re.Pattern[str] = re.compile(r"\b[A-Za-z0-9._%+-]+@[A-Za-z0-9.-]+\.[A-Za-z]{2,}\b")

PII_PATTERNS: list[tuple[str, re.Pattern[str], str, str]] = [
    (
        "NIK",
        NIK_CANDIDATE_PATTERN,
        "high",
        "UU PDP Pasal 4 ayat (3) - Data Pribadi Umum (data yang dikombinasikan untuk "
        "mengidentifikasi seseorang; penafsiran teknis)",
    ),
    (
        "NPWP",
        NPWP_FORMATTED_PATTERN,
        "high",
        "UU PDP Pasal 4 ayat (2) - Data Keuangan Pribadi",
    ),
    (
        "PHONE_ID",
        PHONE_ID_PATTERN,
        "medium",
        "UU PDP Pasal 4 ayat (3) - Data Pribadi Umum (data yang dikombinasikan untuk "
        "mengidentifikasi seseorang; penafsiran teknis)",
    ),
    (
        "EMAIL",
        EMAIL_PATTERN,
        "medium",
        "UU PDP Pasal 4 ayat (3) - Data Pribadi Umum (data yang dikombinasikan untuk "
        "mengidentifikasi seseorang; penafsiran teknis)",
    ),
]


def validate_nik(value: str) -> bool:
    """Validate structural rules of an Indonesian 16-digit NIK.

    Checks:
    - Exactly 16 ASCII digits
    - Valid 2-digit Kemendagri province code
    - Valid calendar birth date (DDMMYY; female adds +40 to DD)
    - Non-zero serial sequence (last 4 digits != "0000")
    """
    if len(value) != 16 or not value.isascii() or not value.isdigit():
        return False
    province = value[:2]
    if province not in VALID_PROVINCE_CODES:
        return False
    if value[12:16] == "0000":
        return False

    raw_day = int(value[6:8])
    month = int(value[8:10])
    year_two = int(value[10:12])
    day = raw_day - 40 if raw_day > 40 else raw_day
    if month < 1 or month > 12 or day < 1 or day > 31:
        return False
    # Use leap-year-safe 2000+YY when YY divisible by 4, else 1900+YY;
    # exact century is ambiguous in 2-digit YY, so accept Feb 29 if YY % 4 == 0.
    ref_year = 2000 + year_two if year_two % 4 == 0 else 1900 + year_two
    max_day = calendar.monthrange(ref_year, month)[1]
    return day <= max_day


def validate_npwp(value: str) -> bool:
    """Validate Indonesian NPWP (15-digit formatted or 16-digit NIK-NPWP)."""
    cleaned = value.strip()
    if NPWP_FORMATTED_PATTERN.fullmatch(cleaned):
        return True
    digits = re.sub(r"[.\-\s]", "", cleaned)
    if len(digits) == 16:
        return validate_nik(digits)
    return False


def validate_phone_id(value: str) -> bool:
    """Validate Indonesian mobile phone number (+628..., 628..., or 08...)."""
    cleaned = re.sub(r"[\s\-]", "", value.strip())
    return bool(PHONE_ID_PATTERN.fullmatch(cleaned))


def scan_pii(text: str, *, strict_nik: bool = True) -> list[dict[str, Any]]:
    """Scan text for Indonesian PII patterns and return sorted finding dicts."""
    findings: list[PiiFinding] = []
    for category, pattern, severity, reference in PII_PATTERNS:
        for match in pattern.finditer(text):
            matched_val = match.group(0)
            if category == "NIK" and strict_nik and not validate_nik(matched_val):
                continue
            findings.append(
                PiiFinding(
                    category=category,
                    value=matched_val,
                    start=match.start(),
                    end=match.end(),
                    severity=severity,
                    reference=reference,
                )
            )
    findings.sort(key=lambda item: (item.start, item.end))
    return [asdict(f) for f in findings]


def redact_pii(text: str, *, strict_nik: bool = True) -> str:
    """Replace detected Indonesian PII spans with category tokens."""
    findings = scan_pii(text, strict_nik=strict_nik)
    if not findings:
        return text
    result = text
    for item in sorted(findings, key=lambda f: int(f["start"]), reverse=True):
        start = int(item["start"])
        end = int(item["end"])
        category = str(item["category"])
        result = f"{result[:start]}[REDACTED_{category}]{result[end:]}"
    return result
