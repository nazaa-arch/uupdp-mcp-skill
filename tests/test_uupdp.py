"""Characterization tests for uupdp-mcp-skill v0.1.0 baseline behavior."""

import io
import json
from pathlib import Path
from unittest.mock import patch

import pytest

from uupdp_mcp import __version__, audit_uupdp, redact_pii, scan_pii
from uupdp_mcp.cli import main as cli_main
from uupdp_mcp.mcp_server import handle_request
from uupdp_mcp.mcp_server import main as mcp_main

SAMPLE_SYSTEM_PATH = Path(__file__).resolve().parent.parent / "examples" / "sample_system.json"


class TestScanAndRedactPii:
    def test_detects_all_four_categories_sorted_by_position(self) -> None:
        text = (
            "NIK 3578011508950001, NPWP 12.345.678.9-012.345, "
            "HP +6281234567890, email budi@example.id"
        )
        findings = scan_pii(text)
        categories = [f["category"] for f in findings]
        assert categories == ["NIK", "NPWP", "PHONE_ID", "EMAIL"]
        assert findings[0]["severity"] == "high"
        assert findings[1]["severity"] == "high"
        assert findings[2]["severity"] == "medium"
        assert findings[3]["severity"] == "medium"

    def test_detects_phone_variants(self) -> None:
        text = "081234567890 dan 6281312345678 dan +6285712345678"
        findings = scan_pii(text)
        assert len(findings) == 3
        assert all(f["category"] == "PHONE_ID" for f in findings)

    def test_negative_cases_return_empty(self) -> None:
        text = "Nomor urut 0012345678901234, kode 12345, tanpa kontak pribadi."
        assert scan_pii(text) == []

    def test_redact_replaces_all_detected_pii(self) -> None:
        text = (
            "NIK 3578011508950001 NPWP 12.345.678.9-012.345 HP 081234567890 email budi@example.id"
        )
        redacted = redact_pii(text)
        assert "[REDACTED_NIK]" in redacted
        assert "[REDACTED_NPWP]" in redacted
        assert "[REDACTED_PHONE_ID]" in redacted
        assert "[REDACTED_EMAIL]" in redacted
        assert "3578011508950001" not in redacted
        assert "12.345.678.9-012.345" not in redacted
        assert "081234567890" not in redacted
        assert "budi@example.id" not in redacted


class TestAuditUupdp:
    def test_non_compliant_status(self) -> None:
        result = audit_uupdp(
            {"system_name": "app", "explicit_consent": True, "encryption_at_rest": True}
        )
        assert result["system_name"] == "app"
        assert result["status"] == "NON_COMPLIANT"
        assert result["passed_count"] == 2
        assert result["failed_count"] == 5
        assert result["score"] == 28.6

    def test_partial_status_on_sample_system(self) -> None:
        metadata = json.loads(SAMPLE_SYSTEM_PATH.read_text(encoding="utf-8"))
        result = audit_uupdp(metadata)
        assert result["system_name"] == "portal-layanan-warga"
        assert result["status"] == "PARTIAL"
        assert result["passed_count"] == 5
        assert result["failed_count"] == 2
        failed_keys = {c["control"] for c in result["failed_controls"]}
        assert failed_keys == {"breach_notification_72h", "dpo_assigned"}

    def test_compliant_status_and_default_name(self) -> None:
        all_true = {
            "explicit_consent": True,
            "purpose_limitation": True,
            "retention_policy": True,
            "encryption_at_rest": True,
            "breach_notification_72h": True,
            "dpo_assigned": True,
            "data_subject_rights": True,
        }
        result = audit_uupdp(all_true)
        assert result["system_name"] == "unnamed-system"
        assert result["status"] == "COMPLIANT"
        assert result["score"] == 100.0
        assert result["failed_controls"] == []


class TestCli:
    def test_cli_scan_text(self, capsys: pytest.CaptureFixture[str]) -> None:
        rc = cli_main(["scan", "--text", "HP 081234567890"])
        assert rc == 0
        data = json.loads(capsys.readouterr().out)
        assert len(data) == 1
        assert data[0]["category"] == "PHONE_ID"

    def test_cli_redact_file(self, tmp_path: Path, capsys: pytest.CaptureFixture[str]) -> None:
        sample = tmp_path / "input.txt"
        sample.write_text("Email: ani@example.id", encoding="utf-8")
        rc = cli_main(["redact", "--file", str(sample)])
        assert rc == 0
        assert "[REDACTED_EMAIL]" in capsys.readouterr().out

    def test_cli_scan_empty_input(self, capsys: pytest.CaptureFixture[str]) -> None:
        rc = cli_main(["scan"])
        assert rc == 0
        assert json.loads(capsys.readouterr().out) == []

    def test_cli_audit_config(self, capsys: pytest.CaptureFixture[str]) -> None:
        rc = cli_main(["audit", "--config", str(SAMPLE_SYSTEM_PATH)])
        assert rc == 0
        data = json.loads(capsys.readouterr().out)
        assert data["system_name"] == "portal-layanan-warga"
        assert data["status"] == "PARTIAL"


class TestMcpServer:
    def test_initialize_and_tools_list(self) -> None:
        init_resp = handle_request({"jsonrpc": "2.0", "id": 1, "method": "initialize"})
        assert init_resp["result"]["serverInfo"]["name"] == "uupdp-mcp-skill"
        assert __version__

        list_resp = handle_request({"jsonrpc": "2.0", "id": 2, "method": "tools/list"})
        assert len(list_resp["result"]["tools"]) == 3

    def test_tools_call_all_tools(self) -> None:
        scan_resp = handle_request(
            {
                "jsonrpc": "2.0",
                "id": 3,
                "method": "tools/call",
                "params": {"name": "scan_indonesian_pii", "arguments": {"text": "081234567890"}},
            }
        )
        scan_payload = json.loads(scan_resp["result"]["content"][0]["text"])
        assert scan_payload[0]["category"] == "PHONE_ID"

        redact_resp = handle_request(
            {
                "jsonrpc": "2.0",
                "id": 4,
                "method": "tools/call",
                "params": {"name": "redact_indonesian_pii", "arguments": {"text": "a@b.co"}},
            }
        )
        redact_payload = json.loads(redact_resp["result"]["content"][0]["text"])
        assert redact_payload["redacted_text"] == "[REDACTED_EMAIL]"

        audit_resp = handle_request(
            {
                "jsonrpc": "2.0",
                "id": 5,
                "method": "tools/call",
                "params": {"name": "audit_uupdp_compliance", "arguments": {"metadata": {}}},
            }
        )
        audit_payload = json.loads(audit_resp["result"]["content"][0]["text"])
        assert audit_payload["status"] == "NON_COMPLIANT"

    def test_unknown_tool_and_method_errors(self) -> None:
        bad_tool = handle_request(
            {
                "jsonrpc": "2.0",
                "id": 6,
                "method": "tools/call",
                "params": {"name": "nope", "arguments": {}},
            }
        )
        assert bad_tool["error"]["code"] == -32601

        bad_method = handle_request({"jsonrpc": "2.0", "id": 7, "method": "unknown/method"})
        assert bad_method["error"]["code"] == -32601

    def test_stdio_main_loop(self) -> None:
        req = json.dumps({"jsonrpc": "2.0", "id": 9, "method": "tools/list"})
        fake_in = io.StringIO(f"\n{req}\n")
        fake_out = io.StringIO()
        with patch("sys.stdin", fake_in), patch("sys.stdout", fake_out):
            mcp_main()
        resp = json.loads(fake_out.getvalue().strip())
        assert resp["id"] == 9
        assert len(resp["result"]["tools"]) == 3
