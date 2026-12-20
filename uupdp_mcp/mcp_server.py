"""Minimal JSON-RPC 2.0 MCP server over stdio for UU PDP compliance tools."""

import json
import sys
from typing import Any

from uupdp_mcp.checker import audit_uupdp, redact_pii, scan_pii

TOOLS: list[dict[str, Any]] = [
    {
        "name": "scan_indonesian_pii",
        "description": "Detect Indonesian PII (NIK, NPWP, phone numbers, emails) in text.",
        "inputSchema": {
            "type": "object",
            "properties": {"text": {"type": "string"}},
            "required": ["text"],
        },
    },
    {
        "name": "redact_indonesian_pii",
        "description": "Redact Indonesian PII from text before logging or LLM calls.",
        "inputSchema": {
            "type": "object",
            "properties": {"text": {"type": "string"}},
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
]


def handle_request(req: dict[str, Any]) -> dict[str, Any]:
    req_id = req.get("id")
    method = req.get("method")
    params: dict[str, Any] = req.get("params", {})

    if method == "initialize":
        result: dict[str, Any] = {
            "protocolVersion": "2024-11-05",
            "capabilities": {"tools": {}},
            "serverInfo": {"name": "uupdp-mcp-skill", "version": "0.1.0"},
        }
    elif method == "tools/list":
        result = {"tools": TOOLS}
    elif method == "tools/call":
        name = params.get("name")
        args: dict[str, Any] = params.get("arguments", {})
        payload: Any
        if name == "scan_indonesian_pii":
            payload = scan_pii(str(args.get("text", "")))
        elif name == "redact_indonesian_pii":
            payload = {"redacted_text": redact_pii(str(args.get("text", "")))}
        elif name == "audit_uupdp_compliance":
            payload = audit_uupdp(dict(args.get("metadata", {})))
        else:
            return {
                "jsonrpc": "2.0",
                "id": req_id,
                "error": {"code": -32601, "message": f"Unknown tool: {name}"},
            }
        result = {"content": [{"type": "text", "text": json.dumps(payload, ensure_ascii=False)}]}
    else:
        return {
            "jsonrpc": "2.0",
            "id": req_id,
            "error": {"code": -32601, "message": f"Unknown method: {method}"},
        }

    return {"jsonrpc": "2.0", "id": req_id, "result": result}


def main() -> None:
    for line in sys.stdin:
        line = line.strip()
        if not line:
            continue
        response = handle_request(json.loads(line))
        sys.stdout.write(json.dumps(response, ensure_ascii=False) + "\n")
        sys.stdout.flush()


if __name__ == "__main__":
    main()
