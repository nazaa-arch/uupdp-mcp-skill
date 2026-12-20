"""Unit tests for the reusable Indonesian PII validator module."""

from uupdp_mcp.pii import (
    redact_pii,
    scan_pii,
    validate_nik,
    validate_npwp,
    validate_phone_id,
)


class TestNikValidation:
    def test_valid_male_and_female_synthetic_niks(self) -> None:
        # Male: 15-08-1995, Jawa Timur (35)
        assert validate_nik("3578011508950001") is True
        # Female: day 15 + 40 = 55, 55-08-1995, DKI Jakarta (31)
        assert validate_nik("3171025508950002") is True
        # Female boundary: day 31 + 40 = 71, 71-08-1995 (catches offset != 40)
        assert validate_nik("3171027108950003") is True
        # Female invalid: day 32 + 40 = 72
        assert validate_nik("3171027208950003") is False
        # Leap day Feb 29, 2000 (00 % 4 == 0)
        assert validate_nik("3273012902000001") is True

    def test_invalid_niks_rejected(self) -> None:
        assert validate_nik("357801150895000") is False  # 15 digits
        assert validate_nik("0078011508950001") is False  # invalid province 00
        assert validate_nik("3578013102950001") is False  # Feb 31
        assert validate_nik("3578010008950001") is False  # day 00
        assert validate_nik("3578014008950001") is False  # day 40 (female day 0)
        assert validate_nik("3578011513950001") is False  # month 13
        assert validate_nik("3578011508950000") is False  # zero serial


class TestNpwpAndPhoneValidation:
    def test_npwp_15_and_16_digit(self) -> None:
        assert validate_npwp("12.345.678.9-012.345") is True
        assert validate_npwp("3578011508950001") is True  # 16-digit NIK-NPWP
        assert validate_npwp("12345") is False
        assert validate_npwp("0078011508950001") is False  # invalid NIK-NPWP

    def test_phone_id_validation(self) -> None:
        assert validate_phone_id("081234567890") is True
        assert validate_phone_id("+62 812-3456-7890") is True
        assert validate_phone_id("6285712345678") is True
        assert validate_phone_id("0211234567") is False  # landline, not mobile 08
        assert validate_phone_id("08123") is False  # too short


def test_scan_and_redact_skip_invalid_nik_in_strict_mode() -> None:
    text = "OrderID 3578013102950001 bukan NIK valid, tapi 3578011508950001 valid."
    findings = scan_pii(text)
    assert len(findings) == 1
    assert findings[0]["value"] == "3578011508950001"

    redacted = redact_pii(text)
    assert "3578013102950001" in redacted
    assert "[REDACTED_NIK]" in redacted
    assert "3578011508950001" not in redacted
    assert redact_pii("teks bersih tanpa pii") == "teks bersih tanpa pii"
    assert (
        redact_pii("NIK 3578011508950001 dan HP 081234567890")
        == "NIK [REDACTED_NIK] dan HP [REDACTED_PHONE_ID]"
    )
