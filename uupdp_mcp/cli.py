"""CLI interface for uupdp-mcp-skill."""

import argparse
import json
import sys
from collections.abc import Sequence
from pathlib import Path

from uupdp_mcp.checker import audit_uupdp, redact_pii, scan_pii


def main(argv: Sequence[str] | None = None) -> int:
    parser = argparse.ArgumentParser(prog="uupdp-mcp", description="UU PDP & Indonesian PII CLI")
    sub = parser.add_subparsers(dest="command", required=True)

    scan_p = sub.add_parser("scan", help="Scan text or file for Indonesian PII")
    scan_p.add_argument("--text", type=str, help="Inline text to scan")
    scan_p.add_argument("--file", type=Path, help="Path to text file")

    redact_p = sub.add_parser("redact", help="Redact Indonesian PII from text or file")
    redact_p.add_argument("--text", type=str, help="Inline text to redact")
    redact_p.add_argument("--file", type=Path, help="Path to text file")

    audit_p = sub.add_parser("audit", help="Audit JSON system metadata against UU PDP")
    audit_p.add_argument("--config", type=Path, required=True, help="Path to metadata JSON file")

    args = parser.parse_args(argv)

    if args.command in ("scan", "redact"):
        if args.text is not None:
            content: str = args.text
        elif args.file is not None:
            content = args.file.read_text(encoding="utf-8")
        else:
            content = ""

        if args.command == "scan":
            print(json.dumps(scan_pii(content), indent=2, ensure_ascii=False))
        else:
            print(redact_pii(content))
        return 0

    if args.command == "audit":
        metadata = json.loads(args.config.read_text(encoding="utf-8"))
        print(json.dumps(audit_uupdp(metadata), indent=2, ensure_ascii=False))
        return 0

    return 1


if __name__ == "__main__":
    sys.exit(main())
