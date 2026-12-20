"""Tests for catalog MCP tools and catalog CLI subcommands."""

import io
import json
from pathlib import Path
from unittest.mock import patch

import pytest

from uupdp_mcp.cli import main as cli_main
from uupdp_mcp.mcp_server import handle_request
from uupdp_mcp.mcp_server import main as mcp_main


def test_mcp_get_control_success_and_not_found() -> None:
    resp = handle_request(
        {
            "jsonrpc": "2.0",
            "id": 10,
            "method": "tools/call",
            "params": {
                "name": "get_control",
                "arguments": {"control_id": "uupdp-053-dpo"},
            },
        }
    )
    payload = json.loads(resp["result"]["content"][0]["text"])
    assert payload["control"]["id"] == "uupdp-053-dpo"
    assert "151/PUU-XXII/2024" in payload["control"]["citation"]["court_decision"]
    assert "bukan nasihat hukum" in payload["disclaimer"].lower()

    missing = handle_request(
        {
            "jsonrpc": "2.0",
            "id": 11,
            "method": "tools/call",
            "params": {"name": "get_control", "arguments": {"control_id": "does-not-exist"}},
        }
    )
    assert missing["error"]["code"] == -32602


def test_mcp_search_obligations() -> None:
    resp = handle_request(
        {
            "jsonrpc": "2.0",
            "id": 12,
            "method": "tools/call",
            "params": {
                "name": "search_obligations",
                "arguments": {"query": "enkripsi", "role": "prosesor"},
            },
        }
    )
    payload = json.loads(resp["result"]["content"][0]["text"])
    assert payload["count"] >= 1
    assert any(c["id"] == "uupdp-035-security-encryption" for c in payload["controls"])


def test_mcp_map_system_to_controls() -> None:
    resp = handle_request(
        {
            "jsonrpc": "2.0",
            "id": 13,
            "method": "tools/call",
            "params": {
                "name": "map_system_to_controls",
                "arguments": {
                    "profile": {
                        "role": "pengendali",
                        "cross_border_transfer": True,
                        "automated_decision_making": True,
                    }
                },
            },
        }
    )
    payload = json.loads(resp["result"]["content"][0]["text"])
    ids = {c["id"] for c in payload["controls"]}
    assert "uupdp-056-crossborder-transfer" in ids
    assert "uupdp-010-automated-decision-optout" in ids


def test_mcp_stdio_handles_invalid_json() -> None:
    fake_in = io.StringIO("{not-valid-json\n")
    fake_out = io.StringIO()
    with patch("sys.stdin", fake_in), patch("sys.stdout", fake_out):
        mcp_main()
    resp = json.loads(fake_out.getvalue().strip())
    assert resp["error"]["code"] == -32700


def test_cli_catalog_commands(tmp_path: Path, capsys: pytest.CaptureFixture[str]) -> None:
    assert cli_main(["catalog", "get", "uupdp-046-breach-notification"]) == 0
    out = json.loads(capsys.readouterr().out)
    assert out["id"] == "uupdp-046-breach-notification"

    assert cli_main(["catalog", "get", "unknown-id"]) == 1
    capsys.readouterr()

    assert cli_main(["catalog", "search", "--query", "DPIA"]) == 0
    search_out = json.loads(capsys.readouterr().out)
    assert any(c["id"] == "uupdp-034-dpia" for c in search_out)

    prof = tmp_path / "profile.json"
    prof.write_text(json.dumps({"role": "prosesor"}), encoding="utf-8")
    assert cli_main(["catalog", "map", "--profile", str(prof)]) == 0
    map_out = json.loads(capsys.readouterr().out)
    assert all("prosesor" in c["roles"] for c in map_out)
