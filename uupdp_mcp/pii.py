"""Reusable, context-aware Indonesian PII validators, scanner, and redactor.

Designed to be imported directly by downstream compliance repositories
(e.g., dataset/prompt scanners, DPIA kits, LLM gateways, and incident trackers).

Backward-compatible with the frozen v1.x public API while supporting:
- Separated Indonesian phone numbers (hyphens, spaces, dots, parentheses, +62 (0))
- Contiguous & separated 16-digit NIK and Kartu Keluarga (NO_KK) validation
- Formatted, hyphenated, contextual 15/16-digit NPWP and 22-digit NITKU
- Standard & obfuscated Indonesian emails ([at]/(at)/fullwidth ＠/[dot])
- Luhn-validated PAYMENT_CARD with Jawa Timur (35xx) NIK anti-collision
- Contextual BANK_ACCOUNT_ID, BPJS_ID, and PASSPORT_ID detection
- Clause-scoped negative-context suppression to eliminate false positives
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


_REF_UMUM_INTERP = (
    "UU PDP Pasal 4 ayat (3) - Data Pribadi Umum (data yang dikombinasikan untuk "
    "mengidentifikasi seseorang; penafsiran teknis)"
)
_REF_KK = (
    "UU PDP Pasal 4 ayat (3) - Data Pribadi Umum (identitas Kartu Keluarga; penafsiran teknis)"
)
_REF_PASSPORT = "UU PDP Pasal 4 ayat (3) - Data Pribadi Umum (nomor paspor; penafsiran teknis)"
_REF_KEUANGAN = "UU PDP Pasal 4 ayat (2) - Data Keuangan Pribadi"
_REF_BPJS = (
    "UU PDP Pasal 4 ayat (2) & ayat (3) - Data Kesehatan / Jaminan Sosial (penafsiran teknis)"
)

# Publicly exported baseline regexes (preserved for v1.x compatibility).
NIK_CANDIDATE_PATTERN: re.Pattern[str] = re.compile(r"\b\d{16}\b")
NPWP_FORMATTED_PATTERN: re.Pattern[str] = re.compile(r"\b\d{2}\.\d{3}\.\d{3}\.\d-\d{3}\.\d{3}\b")

_PHONE_PREFIX = r"(?:\(\+62\)[ \-.]?|\+62[ \-.]?(?:\(0\)[ \-.]?)?|62[ \-.]?(?:\(0\)[ \-.]?)?|0)"
_PHONE_LOCAL = r"8[1-9](?:[ \-.]?\d){7,10}"
_PHONE_PAREN_LOCAL = r"\(08[1-9]\d?\)[ \-.]?\d{2,4}(?:[ \-.]?\d{2,4}){1,3}"
PHONE_ID_PATTERN: re.Pattern[str] = re.compile(
    rf"(?<![\d.\-])(?:{_PHONE_PREFIX}{_PHONE_LOCAL}|{_PHONE_PAREN_LOCAL})(?!\d)"
)
_PHONE_NORMALIZED_RE: re.Pattern[str] = re.compile(r"^08[1-9]\d{7,10}$")

EMAIL_PATTERN: re.Pattern[str] = re.compile(r"\b[A-Za-z0-9._%+-]+@[A-Za-z0-9.-]+\.[A-Za-z]{2,}\b")

# Extended patterns used by scan_pii.
_NIK_FLEX_PATTERN: re.Pattern[str] = re.compile(
    r"(?<!\d)(?:\d{16}|\d{4}([ \-.])\d{4}\1\d{4}\1\d{4}|\d{6}([ \-.])\d{6}\2\d{4})(?!\d)"
)
_NPWP_ALT_PATTERN: re.Pattern[str] = re.compile(
    r"(?<!\d)\d{2}[ \-]\d{3}[ \-]\d{3}[ \-]\d[ \-]\d{3}[ \-]\d{3}(?!\d)"
)
_NPWP_RAW_CONTEXT_PATTERN: re.Pattern[str] = re.compile(r"(?<!\d)(?:\d{22}|\d{16}|\d{15})(?!\d)")
_EMAIL_OBFUSCATED_PATTERN: re.Pattern[str] = re.compile(
    r"(?<![A-Za-z0-9._%+-])[A-Za-z0-9._%+-]+"
    r"(?:\s*(?:\[at\]|\(at\)|＠)\s*|\s*@\s*)"
    r"[A-Za-z0-9-]+(?:\s*(?:\[dot\]|\(dot\)|．|\.)\s*[A-Za-z0-9-]+)+"
    r"(?![A-Za-z0-9])",
    re.IGNORECASE,
)
_CARD_CANDIDATE_PATTERN: re.Pattern[str] = re.compile(
    r"(?<!\d)(?:\d{4}([ \-])\d{4}\1\d{4}\1\d{4}|\d{4}[ \-]\d{6}[ \-]\d{5}|\d{13,19})(?!\d)"
)
_BANK_ACCOUNT_PATTERN: re.Pattern[str] = re.compile(
    r"(?<!\d)(?:\d{3,4}(?:[ \-]\d{3,4}){2,3}|\d{10,16})(?!\d)"
)
_BPJS_PATTERN: re.Pattern[str] = re.compile(
    r"(?<!\d)(?:\d{4}[ \-]\d{4}[ \-]\d{5}|\d{13}|\d{11})(?!\d)"
)
_PASSPORT_PATTERN: re.Pattern[str] = re.compile(r"\b[A-Z]{1,2}[ \-]?\d{6,7}\b")

# Clause-level context cue regexes (keep abbreviations like "no." / "rek." intact).
_CLAUSE_BACK_BREAK_RE: re.Pattern[str] = re.compile(
    r"[,\n;|]|(?<!\bno)(?<!\brek)(?<!\btelp)(?<!\btgl)(?<!\bjl)(?<!\ban)\.\s+",
    re.IGNORECASE,
)
_CLAUSE_FWD_BREAK_RE: re.Pattern[str] = re.compile(r"[,\n;|]")

_POSITIVE_NIK_CUE_RE: re.Pattern[str] = re.compile(
    r"\b(?:nik|e-?ktp|ktp|kependudukan|identitas\s+penduduk|nomor\s+induk\s+kependudukan)\b",
    re.IGNORECASE,
)
_STRICT_NIK_CUE_RE: re.Pattern[str] = re.compile(
    r"\b(?:nik|e-?ktp|ktp|kependudukan|identitas|penduduk|pemohon|warga)\b",
    re.IGNORECASE,
)
_POSITIVE_PHONE_CUE_RE: re.Pattern[str] = re.compile(
    r"\b(?:no\.?\s*hp|nomor\s+hp|hp|handphone|ponsel|telepon|telp|tel|wa|whatsapp|"
    r"kontak|hubungi|mobile|seluler|call|sms)\b",
    re.IGNORECASE,
)
_NEGATIVE_ID_CUE_RE: re.Pattern[str] = re.compile(
    r"\b(?:kartu\s+loyalitas|loyalty(?:\s+card|\s+id)?|member\s*id|nomor\s+anggota|"
    r"no\.?\s*anggota|order\s*id|orderid|no\.?\s*order|nomor\s+order|nomor\s+pesanan|"
    r"no\.?\s*pesanan|pesanan|transaksi|no\.?\s*trx|trx\s*id|trx|invoice|no\.?\s*inv|"
    r"kwitansi|no\.?\s*resi|nomor\s+resi|resi|awb|waybill|batch\s*id|batch|"
    r"kode\s+referensi|no\.?\s*referensi|referensi|ref\s*id|voucher|kode\s+promo|"
    r"serial\s+number|nomor\s+seri|no\.?\s*seri|barcode|sku|ean|imei|iccid|"
    r"trace\s*id|span\s*id|request\s*id|correlation\s*id|session\s*id|"
    r"token\s+listrik|no\.?\s*meter|id\s+pelanggan|virtual\s+account|no\.?\s*va|"
    r"nomor\s+va|kode\s+billing|kode\s+bayar|timestamp|epoch|ticket\s*id|tiket|"
    r"internal\s+id|tracking)\b",
    re.IGNORECASE,
)
_KK_CUE_RE: re.Pattern[str] = re.compile(
    r"(?:\b(?:no\.?\s*kk|nomor\s+kk|nomor\s+kartu\s+keluarga|kartu\s+keluarga)\b|\bkk\s*[:#\-]\s*$)",
    re.IGNORECASE,
)
_TAX_CUE_RE: re.Pattern[str] = re.compile(
    r"\b(?:npwp|nitku|wajib\s+pajak|no\.?\s*pajak|nomor\s+pajak)\b",
    re.IGNORECASE,
)
_CARD_CUE_RE: re.Pattern[str] = re.compile(
    r"\b(?:kartu\s+kredit|kartu\s+debit|credit\s+card|debit\s+card|visa|mastercard|"
    r"amex|jcb|gpn|no\.?\s*kartu|nomor\s+kartu|card\s+number|cc)\b",
    re.IGNORECASE,
)
_BANK_CUE_RE: re.Pattern[str] = re.compile(
    r"\b(?:no\.?\s*rekening|nomor\s+rekening|rekening|no\.?\s*rek|rek\.?|norek|"
    r"bank\s+(?:bca|bri|mandiri|bni|bsi|cimb|permata|danamon|btn|jago|seabank|ocbc)|"
    r"bca|bri|mandiri|bni|bsi)\b",
    re.IGNORECASE,
)
_VA_CUE_RE: re.Pattern[str] = re.compile(
    r"\b(?:virtual\s+account|no\.?\s*va|nomor\s+va|kode\s+bayar|kode\s+billing)\b",
    re.IGNORECASE,
)
_BPJS_CUE_RE: re.Pattern[str] = re.compile(
    r"\b(?:bpjs(?:\s+(?:kesehatan|ketenagakerjaan|tk))?|no\.?\s*kis|kartu\s+kis|"
    r"no\.?\s*jkn|jamsostek|kpj)\b",
    re.IGNORECASE,
)
_PASSPORT_CUE_RE: re.Pattern[str] = re.compile(
    r"\b(?:no\.?\s*paspor|nomor\s+paspor|paspor|passport(?:\s+no\.?)?)\b",
    re.IGNORECASE,
)

# Publicly exported baseline table (preserved for v1.x compatibility).
PII_PATTERNS: list[tuple[str, re.Pattern[str], str, str]] = [
    ("NIK", NIK_CANDIDATE_PATTERN, "high", _REF_UMUM_INTERP),
    ("NPWP", NPWP_FORMATTED_PATTERN, "high", _REF_KEUANGAN),
    ("PHONE_ID", PHONE_ID_PATTERN, "medium", _REF_UMUM_INTERP),
    ("EMAIL", EMAIL_PATTERN, "medium", _REF_UMUM_INTERP),
]

_CATEGORY_PRIORITY: dict[str, int] = {
    "NO_KK": 4,
    "NPWP": 4,
    "PAYMENT_CARD": 4,
    "BPJS_ID": 4,
    "PASSPORT_ID": 4,
    "BANK_ACCOUNT_ID": 3,
    "NIK": 2,
    "EMAIL": 2,
    "PHONE_ID": 1,
}


def validate_luhn(value: str) -> bool:
    """Validate a numeric string with the ISO/IEC 7812 Luhn checksum."""
    digits = re.sub(r"[\s\-]", "", value)
    if not digits.isascii() or not digits.isdigit() or len(digits) < 12:
        return False
    total = 0
    for idx, ch in enumerate(reversed(digits)):
        num = int(ch)
        if idx % 2 == 1:
            num *= 2
            if num > 9:
                num -= 9
        total += num
    return total % 10 == 0


def _has_valid_card_iin(digits: str) -> bool:
    """Return True if digits start with a supported card IIN prefix."""
    if len(digits) < 13 or len(digits) > 19:
        return False
    if digits.startswith("4"):
        return len(digits) in (13, 16, 19)
    prefix2 = int(digits[:2])
    prefix4 = int(digits[:4])
    if 51 <= prefix2 <= 55 or 2221 <= prefix4 <= 2720:
        return len(digits) == 16
    if prefix2 in (34, 37):
        return len(digits) == 15
    if 3528 <= prefix4 <= 3589:
        return 16 <= len(digits) <= 19
    return prefix2 in (60, 62) and 16 <= len(digits) <= 19


def _valid_ddmmyy(digits: str, *, allow_female_offset: bool) -> bool:
    """Validate 16-digit Indonesian Kemendagri province + DDMMYY + non-zero serial."""
    if len(digits) != 16 or not digits.isascii() or not digits.isdigit():
        return False
    if digits[:2] not in VALID_PROVINCE_CODES:
        return False
    if digits[12:16] == "0000":
        return False
    raw_day = int(digits[6:8])
    month = int(digits[8:10])
    year_two = int(digits[10:12])
    day = raw_day - 40 if (allow_female_offset and raw_day > 40) else raw_day
    if month < 1 or month > 12 or day < 1 or day > 31:
        return False
    # Century is ambiguous in 2-digit YY; accept Feb 29 when YY % 4 == 0.
    ref_year = 2000 + year_two if year_two % 4 == 0 else 1900 + year_two
    return day <= calendar.monthrange(ref_year, month)[1]


def validate_nik(value: str) -> bool:
    """Validate structural rules of an Indonesian 16-digit NIK.

    Checks:
    - Exactly 16 ASCII digits
    - Valid 2-digit Kemendagri province code
    - Valid calendar birth date (DDMMYY; female adds +40 to DD)
    - Non-zero serial sequence (last 4 digits != "0000")
    """
    return _valid_ddmmyy(value, allow_female_offset=True)


def validate_npwp(value: str) -> bool:
    """Validate Indonesian NPWP (15-digit, 16-digit NIK-NPWP, or 22-digit NITKU)."""
    cleaned = value.strip()
    if NPWP_FORMATTED_PATTERN.fullmatch(cleaned) or _NPWP_ALT_PATTERN.fullmatch(cleaned):
        digits_fmt = re.sub(r"[.\-\s]", "", cleaned)
        return digits_fmt != "0" * 15
    digits = re.sub(r"[.\-\s]", "", cleaned)
    if not digits.isascii() or not digits.isdigit():
        return False
    if len(digits) == 15:
        return digits != "0" * 15
    if len(digits) == 16:
        return validate_nik(digits)
    if len(digits) == 22:
        return validate_nik(digits[:16]) or (digits[:15] != "0" * 15)
    return False


def _normalize_phone_id(value: str) -> str:
    """Normalize Indonesian mobile number formatting into local 08... digits."""
    cleaned = re.sub(r"[\s.\-()]", "", value.strip())
    if cleaned.startswith("+620"):
        return f"0{cleaned[4:]}"
    if cleaned.startswith("+62"):
        return f"0{cleaned[3:]}"
    if cleaned.startswith("620"):
        return f"0{cleaned[3:]}"
    if cleaned.startswith("62"):
        return f"0{cleaned[2:]}"
    return cleaned


def validate_phone_id(value: str) -> bool:
    """Validate Indonesian mobile phone number (+628..., 628..., 08..., with separators)."""
    raw = value.strip()
    if "\n" in raw or "\r" in raw:
        return False
    normalized = _normalize_phone_id(raw)
    return bool(_PHONE_NORMALIZED_RE.fullmatch(normalized))


def _extract_clause_before(text: str, start: int, window: int = 56) -> str:
    """Return the clause text immediately before ``start`` (bounded by delimiters)."""
    chunk = text[max(0, start - window) : start]
    breaks = list(_CLAUSE_BACK_BREAK_RE.finditer(chunk))
    if breaks:
        chunk = chunk[breaks[-1].end() :]
    return chunk


def _last_match_end(pattern: re.Pattern[str], text: str) -> int:
    """Return end index of the rightmost match, or -1 if none found."""
    last = -1
    for m in pattern.finditer(text):
        last = m.end()
    return last


def _suppressed_by_context(
    clause_before: str,
    positive_re: re.Pattern[str],
    negative_re: re.Pattern[str],
) -> bool:
    """Return True if a negative cue appears closer than any positive cue."""
    neg_end = _last_match_end(negative_re, clause_before)
    if neg_end == -1:
        return False
    pos_end = _last_match_end(positive_re, clause_before)
    return neg_end > pos_end


def _resolve_overlaps(candidates: list[PiiFinding]) -> list[PiiFinding]:
    """Resolve overlapping spans by keeping higher-specificity (then longer) findings."""
    ranked = sorted(
        candidates,
        key=lambda f: (
            -_CATEGORY_PRIORITY.get(f.category, 0),
            -(f.end - f.start),
            f.start,
        ),
    )
    accepted: list[PiiFinding] = []
    for cand in ranked:
        if any(cand.start < keep.end and cand.end > keep.start for keep in accepted):
            continue
        accepted.append(cand)
    accepted.sort(key=lambda f: (f.start, f.end))
    return accepted


def scan_pii(
    text: str,
    *,
    strict_nik: bool = True,
    context_aware: bool = True,
    require_nik_context: bool = False,
) -> list[dict[str, Any]]:
    """Scan text for Indonesian PII patterns and return sorted, deduplicated finding dicts.

    Parameters
    ----------
    text:
        Input string to inspect.
    strict_nik:
        When True (default), validate 16-digit NIK province code, calendar date, and serial.
    context_aware:
        When True (default), suppress likely non-PII numbers (e.g. loyalty cards, order IDs,
        batch IDs, tracking numbers) based on same-clause cues.
    require_nik_context:
        When True, require an explicit identity cue (NIK/KTP/kependudukan/etc.) in the same
        clause before flagging a 16-digit candidate as NIK.
    """
    candidates: list[PiiFinding] = []

    # 1. Formatted NPWP (15-digit dotted or hyphen/space formatted) — unconditional.
    for pat in (NPWP_FORMATTED_PATTERN, _NPWP_ALT_PATTERN):
        for match in pat.finditer(text):
            val = match.group(0)
            if validate_npwp(val):
                candidates.append(
                    PiiFinding("NPWP", val, match.start(), match.end(), "high", _REF_KEUANGAN)
                )

    # 2. Contextual unformatted NPWP (15-digit), NIK-NPWP (16-digit), NITKU (22-digit).
    for match in _NPWP_RAW_CONTEXT_PATTERN.finditer(text):
        val = match.group(0)
        clause = _extract_clause_before(text, match.start())
        if _TAX_CUE_RE.search(clause) and validate_npwp(val):
            candidates.append(
                PiiFinding("NPWP", val, match.start(), match.end(), "high", _REF_KEUANGAN)
            )

    # 3. Payment cards (Luhn + IIN check with Jawa Timur 35xx NIK anti-collision).
    for match in _CARD_CANDIDATE_PATTERN.finditer(text):
        val = match.group(0)
        digits = re.sub(r"[\s\-]", "", val)
        if not (_has_valid_card_iin(digits) and validate_luhn(digits)):
            continue
        clause = _extract_clause_before(text, match.start())
        has_card_cue = bool(_CARD_CUE_RE.search(clause))
        if context_aware and not has_card_cue and _NEGATIVE_ID_CUE_RE.search(clause):
            continue
        if not has_card_cue and digits[:2] in VALID_PROVINCE_CODES:
            # Avoid colliding with valid Indonesian NIKs (e.g. Jawa Timur 35xx vs JCB 3528-3589).
            is_grouped = bool(re.fullmatch(r"\d{4}([ \-])\d{4}\1\d{4}\1\d{4}", val))
            if not (is_grouped and not validate_nik(digits)):
                continue
        candidates.append(
            PiiFinding("PAYMENT_CARD", val, match.start(), match.end(), "high", _REF_KEUANGAN)
        )

    # 4. NIK & contextual Kartu Keluarga (NO_KK), contiguous or separated (4-4-4-4 / 6-6-4).
    for match in _NIK_FLEX_PATTERN.finditer(text):
        val = match.group(0)
        digits = re.sub(r"[ \-.]", "", val)
        if strict_nik and not validate_nik(digits):
            continue
        clause = _extract_clause_before(text, match.start())
        if _KK_CUE_RE.search(clause) and _valid_ddmmyy(digits, allow_female_offset=False):
            candidates.append(PiiFinding("NO_KK", val, match.start(), match.end(), "high", _REF_KK))
            continue
        if context_aware and _suppressed_by_context(
            clause, _POSITIVE_NIK_CUE_RE, _NEGATIVE_ID_CUE_RE
        ):
            continue
        if require_nik_context and not _STRICT_NIK_CUE_RE.search(clause):
            continue
        candidates.append(
            PiiFinding("NIK", val, match.start(), match.end(), "high", _REF_UMUM_INTERP)
        )

    # 5. Indonesian BPJS Kesehatan / Ketenagakerjaan (contextual).
    for match in _BPJS_PATTERN.finditer(text):
        clause = _extract_clause_before(text, match.start())
        if _BPJS_CUE_RE.search(clause):
            candidates.append(
                PiiFinding("BPJS_ID", match.group(0), match.start(), match.end(), "high", _REF_BPJS)
            )

    # 6. Indonesian bank account numbers (contextual, excluding Virtual Accounts).
    for match in _BANK_ACCOUNT_PATTERN.finditer(text):
        val = match.group(0)
        clause = _extract_clause_before(text, match.start())
        bank_end = _last_match_end(_BANK_CUE_RE, clause)
        if bank_end == -1:
            continue
        if _VA_CUE_RE.search(clause) and not re.search(
            r"\b(?:no\.?\s*rek|nomor\s+rekening|rekening|norek|rek\.)",
            clause[_last_match_end(_VA_CUE_RE, clause) :],
            re.IGNORECASE,
        ):
            continue
        if _TAX_CUE_RE.search(clause) or _BPJS_CUE_RE.search(clause) or _CARD_CUE_RE.search(clause):
            continue
        if validate_phone_id(val):
            continue
        candidates.append(
            PiiFinding("BANK_ACCOUNT_ID", val, match.start(), match.end(), "high", _REF_KEUANGAN)
        )

    # 7. Indonesian passport numbers (contextual).
    for match in _PASSPORT_PATTERN.finditer(text):
        clause = _extract_clause_before(text, match.start())
        if _PASSPORT_CUE_RE.search(clause):
            candidates.append(
                PiiFinding(
                    "PASSPORT_ID", match.group(0), match.start(), match.end(), "high", _REF_PASSPORT
                )
            )

    # 8. Indonesian mobile phone numbers (contiguous & separated).
    for match in PHONE_ID_PATTERN.finditer(text):
        val = match.group(0)
        if not validate_phone_id(val):
            continue
        clause = _extract_clause_before(text, match.start())
        if context_aware and _suppressed_by_context(
            clause, _POSITIVE_PHONE_CUE_RE, _NEGATIVE_ID_CUE_RE
        ):
            continue
        candidates.append(
            PiiFinding("PHONE_ID", val, match.start(), match.end(), "medium", _REF_UMUM_INTERP)
        )

    # 9. Emails (standard + obfuscated [at]/(at)/＠/[dot]).
    for match in EMAIL_PATTERN.finditer(text):
        candidates.append(
            PiiFinding(
                "EMAIL", match.group(0), match.start(), match.end(), "medium", _REF_UMUM_INTERP
            )
        )
    for match in _EMAIL_OBFUSCATED_PATTERN.finditer(text):
        val = match.group(0)
        if re.search(r"\[at\]|\(at\)|＠|\[dot\]|\(dot\)|．", val, re.IGNORECASE):
            candidates.append(
                PiiFinding("EMAIL", val, match.start(), match.end(), "medium", _REF_UMUM_INTERP)
            )

    resolved = _resolve_overlaps(candidates)
    return [asdict(f) for f in resolved]


def redact_pii(
    text: str,
    *,
    strict_nik: bool = True,
    context_aware: bool = True,
    require_nik_context: bool = False,
) -> str:
    """Replace detected Indonesian PII spans with category tokens."""
    findings = scan_pii(
        text,
        strict_nik=strict_nik,
        context_aware=context_aware,
        require_nik_context=require_nik_context,
    )
    if not findings:
        return text
    result = text
    for item in sorted(findings, key=lambda f: int(f["start"]), reverse=True):
        start = int(item["start"])
        end = int(item["end"])
        category = str(item["category"])
        result = f"{result[:start]}[REDACTED_{category}]{result[end:]}"
    return result
