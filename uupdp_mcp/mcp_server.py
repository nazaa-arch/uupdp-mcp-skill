"""JSON-RPC 2.0 MCP server over stdio for UU PDP control catalog and PII tools."""

from __future__ import annotations

import json
import sys
from typing import Any

from uupdp_mcp import __version__
from uupdp_mcp.catalog import load_catalog
from uupdp_mcp.checker import audit_uupdp, redact_pii, scan_pii

TOOLS: list[dict[str, Any]] = [
    {
        "name": "scan_indonesian_pii",
        "description": (
            "Detect Indonesian PII (NIK, NO_KK, NPWP/NITKU, PHONE_ID, EMAIL, PAYMENT_CARD, "
            "BANK_ACCOUNT_ID, BPJS_ID, PASSPORT_ID) in text with context-aware false-positive "
            "suppression."
        ),
        "inputSchema": {
            "type": "object",
            "properties": {
                "text": {"type": "string"},
                "context_aware": {"type": "boolean", "default": True},
                "require_nik_context": {"type": "boolean", "default": False},
                "include_confidence": {"type": "boolean", "default": False},
                "min_confidence": {"type": "number", "default": 0.0},
                "enable_ner": {"type": "boolean", "default": False},
            },
            "required": ["text"],
        },
    },
    {
        "name": "redact_indonesian_pii",
        "description": (
            "Redact Indonesian PII from text before logging or LLM calls, with context-aware "
            "false-positive suppression."
        ),
        "inputSchema": {
            "type": "object",
            "properties": {
                "text": {"type": "string"},
                "context_aware": {"type": "boolean", "default": True},
                "require_nik_context": {"type": "boolean", "default": False},
                "min_confidence": {"type": "number", "default": 0.0},
                "enable_ner": {"type": "boolean", "default": False},
            },
            "required": ["text"],
        },
    },
    {
        "name": "audit_uupdp_compliance",
        "description": "Audit system privacy metadata against UU PDP No. 27/2022.",
        "inputSchema": {
            "type": "object",
            "properties": {"metadata": {"type": "object"}},
            "required": ["metadata"],
        },
    },
    {
        "name": "get_control",
        "description": (
            "Retrieve a specific UU PDP / PP 33/2026 control by canonical ID or legacy key."
        ),
        "inputSchema": {
            "type": "object",
            "properties": {"control_id": {"type": "string"}},
            "required": ["control_id"],
        },
    },
    {
        "name": "search_obligations",
        "description": (
            "Search UU PDP obligations and controls by keyword and optional role "
            "(pengendali or prosesor)."
        ),
        "inputSchema": {
            "type": "object",
            "properties": {
                "query": {"type": "string"},
                "role": {"type": "string", "enum": ["pengendali", "prosesor"]},
            },
            "required": ["query"],
        },
    },
    {
        "name": "map_system_to_controls",
        "description": (
            "Map a system profile (role, cross_border_transfer, automated_decision_making, "
            "processes_specific_data, public_service, large_scale_monitoring, high_risk_processing)"
            " to applicable UU PDP controls."
        ),
        "inputSchema": {
            "type": "object",
            "properties": {"profile": {"type": "object"}},
            "required": ["profile"],
        },
    },
]


def _call_tool(name: str, args: dict[str, Any]) -> tuple[Any, dict[str, Any] | None]:
    catalog = load_catalog()

    if name == "scan_indonesian_pii":
        return (
            scan_pii(
                str(args.get("text", "")),
                context_aware=bool(args.get("context_aware", True)),
                require_nik_context=bool(args.get("require_nik_context", False)),
                include_confidence=bool(args.get("include_confidence", False)),
                min_confidence=float(args.get("min_confidence", 0.0)),
                enable_ner=bool(args.get("enable_ner", False)),
            ),
            None,
        )
    if name == "redact_indonesian_pii":
        return (
            {
                "redacted_text": redact_pii(
                    str(args.get("text", "")),
                    context_aware=bool(args.get("context_aware", True)),
                    require_nik_context=bool(args.get("require_nik_context", False)),
                    min_confidence=float(args.get("min_confidence", 0.0)),
                    enable_ner=bool(args.get("enable_ner", False)),
                )
            },
            None,
        )
    if name == "audit_uupdp_compliance":
        return audit_uupdp(dict(args.get("metadata", {}))), None
    if name == "get_control":
        control_id = str(args.get("control_id", ""))
        control = catalog.get_control(control_id)
        if control is None:
            return None, {"code": -32602, "message": f"Control not found: {control_id}"}
        return {
            "catalog_version": catalog.manifest.catalog_version,
            "disclaimer": catalog.manifest.disclaimer,
            "control": control.to_dict(),
        }, None
    if name == "search_obligations":
        query = str(args.get("query", ""))
        role_val = args.get("role")
        role = str(role_val) if role_val is not None else None
        matches = catalog.search_obligations(query, role=role)
        return {
            "catalog_version": catalog.manifest.catalog_version,
            "disclaimer": catalog.manifest.disclaimer,
            "count": len(matches),
            "controls": [c.to_dict() for c in matches],
        }, None
    if name == "map_system_to_controls":
        profile = dict(args.get("profile", {}))
        mapped = catalog.map_system_to_controls(profile)
        return {
            "catalog_version": catalog.manifest.catalog_version,
            "disclaimer": catalog.manifest.disclaimer,
            "count": len(mapped),
            "controls": [c.to_dict() for c in mapped],
        }, None

    return None, {"code": -32601, "message": f"Unknown tool: {name}"}


def handle_request(req: dict[str, Any]) -> dict[str, Any]:
    """Process a single JSON-RPC 2.0 MCP request."""
    req_id = req.get("id")
    method = req.get("method")
    params: dict[str, Any] = req.get("params", {})

    if method == "initialize":
        result: dict[str, Any] = {
            "protocolVersion": "2024-11-05",
            "capabilities": {"tools": {}},
            "serverInfo": {"name": "uupdp-mcp-skill", "version": __version__},
        }
    elif method == "tools/list":
        result = {"tools": TOOLS}
    elif method == "tools/call":
        name = str(params.get("name", ""))
        args: dict[str, Any] = dict(params.get("arguments", {}))
        payload, error = _call_tool(name, args)
        if error is not None:
            return {"jsonrpc": "2.0", "id": req_id, "error": error}
        result = {"content": [{"type": "text", "text": json.dumps(payload, ensure_ascii=False)}]}
    else:
        return {
            "jsonrpc": "2.0",
            "id": req_id,
            "error": {"code": -32601, "message": f"Unknown method: {method}"},
        }

    return {"jsonrpc": "2.0", "id": req_id, "result": result}


def main() -> None:
    """Run JSON-RPC 2.0 MCP server loop over stdin/stdout."""
    for line in sys.stdin:
        line = line.strip()
        if not line:
            continue
        try:
            request = json.loads(line)
        except json.JSONDecodeError as exc:
            response: dict[str, Any] = {
                "jsonrpc": "2.0",
                "id": None,
                "error": {"code": -32700, "message": f"Parse error: {exc.msg}"},
            }
        else:
            response = handle_request(request)
        sys.stdout.write(json.dumps(response, ensure_ascii=False) + "\n")
        sys.stdout.flush()


if __name__ == "__main__":
    main()
