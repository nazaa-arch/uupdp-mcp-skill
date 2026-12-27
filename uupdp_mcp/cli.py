"""CLI interface for uupdp-mcp-skill.

Exit codes:
    0: Command completed successfully.
    1: Requested resource (e.g., control ID) was not found or invalid command.
    2: CLI argument parsing error (handled by argparse).
"""

from __future__ import annotations

import argparse
import json
import sys
from collections.abc import Sequence
from pathlib import Path

from uupdp_mcp.catalog import load_catalog
from uupdp_mcp.checker import audit_uupdp, redact_pii, scan_pii


def main(argv: Sequence[str] | None = None) -> int:
    parser = argparse.ArgumentParser(prog="uupdp-mcp", description="UU PDP & Indonesian PII CLI")
    sub = parser.add_subparsers(dest="command", required=True)

    scan_p = sub.add_parser("scan", help="Scan text or file for Indonesian PII")
    scan_p.add_argument("--text", type=str, help="Inline text to scan")
    scan_p.add_argument("--file", type=Path, help="Path to text file")
    scan_p.add_argument(
        "--no-context",
        action="store_true",
        help="Disable clause-level negative-context false-positive suppression",
    )
    scan_p.add_argument(
        "--require-nik-context",
        action="store_true",
        help="Require explicit identity cue (NIK/KTP/etc.) before flagging 16-digit NIKs",
    )
    scan_p.add_argument(
        "--include-confidence",
        action="store_true",
        help="Include confidence scores (0.0-1.0) in each finding",
    )
    scan_p.add_argument(
        "--min-confidence",
        type=float,
        default=0.0,
        help="Minimum confidence threshold (e.g. 0.75 for high-precision mode)",
    )
    scan_p.add_argument(
        "--ner",
        action="store_true",
        help="Enable optional heuristic NER for PERSON_ID and ADDRESS_ID spans",
    )

    redact_p = sub.add_parser("redact", help="Redact Indonesian PII from text or file")
    redact_p.add_argument("--text", type=str, help="Inline text to redact")
    redact_p.add_argument("--file", type=Path, help="Path to text file")
    redact_p.add_argument(
        "--no-context",
        action="store_true",
        help="Disable clause-level negative-context false-positive suppression",
    )
    redact_p.add_argument(
        "--require-nik-context",
        action="store_true",
        help="Require explicit identity cue (NIK/KTP/etc.) before redacting 16-digit NIKs",
    )
    redact_p.add_argument(
        "--min-confidence",
        type=float,
        default=0.0,
        help="Minimum confidence threshold (e.g. 0.75 for high-precision mode)",
    )
    redact_p.add_argument(
        "--ner",
        action="store_true",
        help="Enable optional heuristic NER for PERSON_ID and ADDRESS_ID spans",
    )

    audit_p = sub.add_parser("audit", help="Audit JSON system metadata against UU PDP")
    audit_p.add_argument("--config", type=Path, required=True, help="Path to metadata JSON file")

    cat_p = sub.add_parser("catalog", help="Query the versioned UU PDP / PP 33/2026 catalog")
    cat_sub = cat_p.add_subparsers(dest="catalog_cmd", required=True)

    get_p = cat_sub.add_parser("get", help="Get control details by ID or legacy key")
    get_p.add_argument(
        "control_id", type=str, help="Control ID (e.g. uupdp-046-breach-notification)"
    )

    search_p = cat_sub.add_parser("search", help="Search obligations by keyword")
    search_p.add_argument("--query", type=str, default="", help="Search keyword")
    search_p.add_argument(
        "--role",
        type=str,
        choices=["pengendali", "prosesor"],
        default=None,
        help="Optional role filter",
    )

    map_p = cat_sub.add_parser("map", help="Map system profile JSON to applicable controls")
    map_p.add_argument("--profile", type=Path, required=True, help="Path to system profile JSON")

    args = parser.parse_args(argv)

    if args.command in ("scan", "redact"):
        if args.text is not None:
            content: str = args.text
        elif args.file is not None:
            content = args.file.read_text(encoding="utf-8")
        else:
            content = ""

        if args.command == "scan":
            print(
                json.dumps(
                    scan_pii(
                        content,
                        context_aware=not args.no_context,
                        require_nik_context=bool(args.require_nik_context),
                        include_confidence=bool(args.include_confidence),
                        min_confidence=float(args.min_confidence),
                        enable_ner=bool(args.ner),
                    ),
                    indent=2,
                    ensure_ascii=False,
                )
            )
        else:
            print(
                redact_pii(
                    content,
                    context_aware=not args.no_context,
                    require_nik_context=bool(args.require_nik_context),
                    min_confidence=float(args.min_confidence),
                    enable_ner=bool(args.ner),
                )
            )
        return 0

    if args.command == "audit":
        metadata = json.loads(args.config.read_text(encoding="utf-8"))
        print(json.dumps(audit_uupdp(metadata), indent=2, ensure_ascii=False))
        return 0

    if args.command == "catalog":
        catalog = load_catalog()
        if args.catalog_cmd == "get":
            control = catalog.get_control(args.control_id)
            if control is None:
                print(
                    json.dumps({"error": f"Control not found: {args.control_id}"}),
                    file=sys.stderr,
                )
                return 1
            print(json.dumps(control.to_dict(), indent=2, ensure_ascii=False))
            return 0

        if args.catalog_cmd == "search":
            matches = catalog.search_obligations(args.query, role=args.role)
            print(json.dumps([c.to_dict() for c in matches], indent=2, ensure_ascii=False))
            return 0

        if args.catalog_cmd == "map":
            profile = json.loads(args.profile.read_text(encoding="utf-8"))
            mapped = catalog.map_system_to_controls(profile)
            print(json.dumps([c.to_dict() for c in mapped], indent=2, ensure_ascii=False))
            return 0

    return 1


if __name__ == "__main__":
    sys.exit(main())
