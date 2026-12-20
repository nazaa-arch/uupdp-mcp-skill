import unittest

from uupdp_mcp.checker import audit_uupdp, redact_pii, scan_pii
from uupdp_mcp.mcp_server import handle_request


class TestUupdpMcp(unittest.TestCase):
    def test_scan_and_redact_pii(self):
        text = "NIK 3578011508950001, HP 081234567890, email budi@example.id"
        findings = scan_pii(text)
        categories = {f["category"] for f in findings}
        self.assertIn("NIK", categories)
        self.assertIn("PHONE_ID", categories)
        self.assertIn("EMAIL", categories)

        redacted = redact_pii(text)
        self.assertIn("[REDACTED_NIK]", redacted)
        self.assertIn("[REDACTED_PHONE_ID]", redacted)
        self.assertNotIn("3578011508950001", redacted)

    def test_audit_uupdp(self):
        result = audit_uupdp(
            {"system_name": "app", "explicit_consent": True, "encryption_at_rest": True}
        )
        self.assertEqual(result["status"], "NON_COMPLIANT")
        self.assertEqual(result["passed_count"], 2)

    def test_mcp_tools_list(self):
        resp = handle_request({"jsonrpc": "2.0", "id": 1, "method": "tools/list"})
        self.assertEqual(len(resp["result"]["tools"]), 3)


if __name__ == "__main__":
    unittest.main()
