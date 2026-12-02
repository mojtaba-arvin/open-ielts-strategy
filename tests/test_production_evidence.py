import json
import unittest
from pathlib import Path

from open_ielts_strategy.production_evidence import (
    GATE_IDS, EvidenceValidationError, validate_production_evidence,
)


def pending_record():
    return {
        "schema_version": "1.0",
        "deployment": {
            "environment": "production-eu",
            "source_commit": None,
            "image_digest": None,
            "pack_manifest_sha256": None,
        },
        "gates": {
            gate_id: {
                "status": "pending", "owner": None, "verified_at": None,
                "verified_by": None, "evidence": [], "exception_reason": None,
            }
            for gate_id in GATE_IDS
        },
    }


class ProductionEvidenceTests(unittest.TestCase):
    def test_checked_in_operator_template_is_complete_and_pending(self):
        template_path = Path(__file__).resolve().parents[1] / "docs" / "deployment" / "production-evidence.template.json"
        record = json.loads(template_path.read_text(encoding="utf-8"))
        result = validate_production_evidence(record)
        self.assertEqual(result["gate_count"], len(GATE_IDS))
        self.assertEqual(result["verified_count"], 0)
        self.assertFalse(result["production_ready"])
        self.assertTrue(all(gate["status"] == "pending" for gate in record["gates"].values()))

    def test_pending_template_is_valid_but_not_production_ready(self):
        result = validate_production_evidence(pending_record())
        self.assertTrue(result["valid"])
        self.assertEqual(result["gate_count"], len(GATE_IDS))
        self.assertEqual(result["verified_count"], 0)
        self.assertFalse(result["production_ready"])

    def test_verified_gate_requires_evidence_and_deployment_digests(self):
        record = pending_record()
        gate = record["gates"]["oidc_gateway"]
        gate.update(status="verified", owner="platform-ops",
                    verified_at="2026-12-02T10:00:00Z", verified_by="operator@example.test")
        with self.assertRaisesRegex(EvidenceValidationError, "evidence reference"):
            validate_production_evidence(record)

    def test_verified_gate_accepts_attributed_evidence_and_pinned_deployment(self):
        record = pending_record()
        record["deployment"].update(
            source_commit="a" * 40,
            image_digest="sha256:" + "b" * 64,
            pack_manifest_sha256="sha256:" + "c" * 64,
        )
        record["gates"]["oidc_gateway"].update(
            status="verified", owner="platform-ops",
            verified_at="2026-12-02T10:00:00+00:00",
            verified_by="operator@example.test",
            evidence=[{"uri": "https://evidence.example.test/oidc-test", "description": "Gateway bypass test report", "sha256": None}],
        )
        result = validate_production_evidence(record)
        self.assertEqual(result["verified_count"], 1)
        self.assertFalse(result["production_ready"])

    def test_verification_without_timezone_is_rejected(self):
        record = pending_record()
        record["deployment"].update(source_commit="a" * 40, image_digest="sha256:" + "b" * 64,
                                    pack_manifest_sha256="sha256:" + "c" * 64)
        record["gates"]["tls_and_certificates"].update(
            status="verified", owner="platform-ops", verified_at="2026-12-02T10:00:00",
            verified_by="operator", evidence=[{"uri":"https://evidence.example.test/tls",
            "description":"TLS renewal drill", "sha256":None}],
        )
        with self.assertRaisesRegex(EvidenceValidationError, "timezone"):
            validate_production_evidence(record)

    def test_exception_requires_reason_and_never_counts_as_verified(self):
        record = pending_record()
        record["gates"]["backup_and_disaster_recovery"]["status"] = "exception"
        with self.assertRaisesRegex(EvidenceValidationError, "explicit reason"):
            validate_production_evidence(record)
        record["gates"]["backup_and_disaster_recovery"]["exception_reason"] = "Target cluster not provisioned"
        result = validate_production_evidence(record)
        self.assertEqual(result["verified_count"], 0)

    def test_missing_or_extra_gates_are_rejected(self):
        record = pending_record()
        del record["gates"]["oidc_gateway"]
        with self.assertRaisesRegex(EvidenceValidationError, "inventory mismatch"):
            validate_production_evidence(record)
        record = pending_record()
        record["gates"]["made_up"] = record["gates"].pop("oidc_gateway")
        with self.assertRaisesRegex(EvidenceValidationError, "inventory mismatch"):
            validate_production_evidence(record)

    def test_invalid_status_is_rejected(self):
        record = pending_record()
        record["gates"]["oidc_gateway"]["status"] = "passed"
        with self.assertRaisesRegex(EvidenceValidationError, "status is invalid"):
            validate_production_evidence(record)

    def test_unknown_fields_are_rejected(self):
        record = pending_record()
        record["gates"]["oidc_gateway"]["approval"] = True
        with self.assertRaisesRegex(EvidenceValidationError, "exactly"):
            validate_production_evidence(record)


if __name__ == "__main__":
    unittest.main()
