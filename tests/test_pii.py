"""Unit tests for the reusable, context-aware Indonesian PII validator module."""

from uupdp_mcp.cli import main as cli_main
from uupdp_mcp.mcp_server import handle_request
from uupdp_mcp.pii import (
    redact_pii,
    scan_pii,
    validate_luhn,
    validate_nik,
    validate_npwp,
    validate_phone_id,
)


def _luhn_complete(prefix: str) -> str:
    digits = [int(c) for c in prefix]
    total = 0
    for idx, num in enumerate(reversed(digits)):
        if idx % 2 == 0:
            num *= 2
            if num > 9:
                num -= 9
        total += num
    return prefix + str((10 - (total % 10)) % 10)


class TestNikValidation:
    def test_valid_male_and_female_synthetic_niks(self) -> None:
        assert validate_nik("3578011508950001") is True
        assert validate_nik("3171025508950002") is True
        assert validate_nik("3171027108950003") is True
        assert validate_nik("3171027208950003") is False
        assert validate_nik("3273012902000001") is True

    def test_invalid_niks_rejected(self) -> None:
        assert validate_nik("357801150895000") is False
        assert validate_nik("0078011508950001") is False
        assert validate_nik("3578013102950001") is False
        assert validate_nik("3578010008950001") is False
        assert validate_nik("3578014008950001") is False
        assert validate_nik("3578011513950001") is False
        assert validate_nik("3578011508950000") is False


class TestNpwpPhoneAndLuhn:
    def test_npwp_15_16_and_22_digit(self) -> None:
        assert validate_npwp("12.345.678.9-012.345") is True
        assert validate_npwp("01-234-567-8-901-000") is True
        assert validate_npwp("012345678901000") is True
        assert validate_npwp("3578011508950001") is True
        assert validate_npwp("3578011508950001000001") is True
        assert validate_npwp("12345") is False
        assert validate_npwp("0078011508950001") is False
        assert validate_npwp("0" * 15) is False

    def test_phone_id_validation_with_separators(self) -> None:
        assert validate_phone_id("081234567890") is True
        assert validate_phone_id("0812-3456-7890") is True
        assert validate_phone_id("0812 3456 7890") is True
        assert validate_phone_id("0812.3456.7890") is True
        assert validate_phone_id("+62 812-3456-7890") is True
        assert validate_phone_id("(+62) 813-2233-4455") is True
        assert validate_phone_id("+62 (0) 821 9876 5432") is True
        assert validate_phone_id("(0811) 234-567") is True
        assert validate_phone_id("6285712345678") is True
        assert validate_phone_id("0211234567") is False
        assert validate_phone_id("08123") is False
        assert validate_phone_id("0812\n34567890") is False

    def test_luhn_checksum(self) -> None:
        visa = _luhn_complete("453914880343646")
        assert validate_luhn(visa) is True
        bad = visa[:-1] + str((int(visa[-1]) + 1) % 10)
        assert validate_luhn(bad) is False
        assert validate_luhn("12345") is False
        assert validate_luhn("abcd") is False


class TestExtendedMultiPatternAndContext:
    def test_separated_phones_and_niks(self) -> None:
        text = "NIK 3578 0115 0895 0001, HP 0812-3456-7890, WA (+62) 813.2233.4455"
        findings = scan_pii(text)
        assert [(f["category"], f["value"]) for f in findings] == [
            ("NIK", "3578 0115 0895 0001"),
            ("PHONE_ID", "0812-3456-7890"),
            ("PHONE_ID", "(+62) 813.2233.4455"),
        ]

    def test_obfuscated_emails(self) -> None:
        text = "rina [at] contoh.co.id dan admin(at)kampus(dot)ac(dot)id serta u\uff20contoh.id"
        findings = scan_pii(text)
        assert [f["category"] for f in findings] == ["EMAIL", "EMAIL", "EMAIL"]

    def test_no_kk_bpjs_bank_passport_and_npwp_nitku(self) -> None:
        text = (
            "No. KK: 3578 0112 0512 0001, BPJS Kesehatan 0001234567890, "
            "No. KIS: 0001-2345-67890, rek. 1234567890, paspor C1234567, "
            "NITKU 3578011508950001000001"
        )
        cats = [f["category"] for f in scan_pii(text)]
        assert cats == ["NO_KK", "BPJS_ID", "BPJS_ID", "BANK_ACCOUNT_ID", "PASSPORT_ID", "NPWP"]

    def test_payment_card_vs_jatim_nik_anti_collision(self) -> None:
        jcb_jatim = _luhn_complete("357801150895001")
        # With explicit card context -> PAYMENT_CARD
        assert scan_pii(f"Kartu kredit JCB {jcb_jatim}")[0]["category"] == "PAYMENT_CARD"
        # Valid NIK starting with 3578 (Surabaya) -> NIK, never PAYMENT_CARD
        assert scan_pii("NIK 3578011508950001 terdaftar")[0]["category"] == "NIK"
        # Virtual account must NOT be flagged as BANK_ACCOUNT_ID
        assert scan_pii("Virtual account BCA 12345678901234 untuk bayar") == []

    def test_context_suppression_and_require_nik_context(self) -> None:
        loyalty = "Nomor kartu loyalitas 3171011205900001 belum aktif."
        assert scan_pii(loyalty) == []
        assert len(scan_pii(loyalty, context_aware=False)) == 1

        raw_dump = "3171011205900001"
        assert len(scan_pii(raw_dump)) == 1
        assert scan_pii(raw_dump, require_nik_context=True) == []
        assert len(scan_pii(f"NIK {raw_dump}", require_nik_context=True)) == 1

        # Positive cue in later clause must still be detected
        mixed = "OrderID 3578013102950001 batal, NIK 3578011508950001 valid."
        assert [f["value"] for f in scan_pii(mixed)] == ["3578011508950001"]

    def test_cli_and_mcp_context_flags(self, capsys: object) -> None:
        import json

        import pytest

        assert isinstance(capsys, pytest.CaptureFixture)
        assert cli_main(["scan", "--text", "3171011205900001", "--require-nik-context"]) == 0
        assert json.loads(capsys.readouterr().out) == []

        assert (
            cli_main(
                [
                    "redact",
                    "--text",
                    "Nomor kartu loyalitas 3171011205900001",
                    "--no-context",
                ]
            )
            == 0
        )
        assert "[REDACTED_NIK]" in capsys.readouterr().out

        resp = handle_request(
            {
                "jsonrpc": "2.0",
                "id": 21,
                "method": "tools/call",
                "params": {
                    "name": "scan_indonesian_pii",
                    "arguments": {"text": "3171011205900001", "require_nik_context": True},
                },
            }
        )
        assert json.loads(resp["result"]["content"][0]["text"]) == []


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
