import json
import unittest
from pathlib import Path

from scripts.validate_notebooklm_acceptance import REQUIRED_CASES, validate_report


ROOT = Path(__file__).resolve().parents[1]


def sample_report():
    return {
        "schema_version": 1,
        "pack": {"id": "writing", "version": "1.0.0", "source_count": 2},
        "tested_at": "2026-12-21T12:00:00Z",
        "surface": "web_desktop",
        "account_tier": "free",
        "tester_role": "maintainer",
        "source_set": ["WRT-001", "WRT-002"],
        "test_cases": [
            {"id": case, "status": "pass", "evidence_ref": "https://github.com/example/repo/issues/1", "notes": "Synthetic acceptance evidence."}
            for case in sorted(REQUIRED_CASES)
        ],
        "status": "pass",
        "known_limitations": [],
        "private_data_included": False,
    }


class NotebookLMAcceptanceTests(unittest.TestCase):
    def setUp(self):
        self.schema = json.loads((ROOT / "notebooklm/schemas/acceptance-report.schema.json").read_text(encoding="utf-8"))

    def test_complete_passing_report_is_valid(self):
        self.assertEqual(validate_report(sample_report(), self.schema), [])

    def test_passing_report_with_not_run_case_is_rejected(self):
        report = sample_report()
        report["test_cases"][0]["status"] = "not_run"
        self.assertTrue(any("every required test case passes" in error for error in validate_report(report, self.schema)))

    def test_duplicate_or_missing_test_case_is_rejected(self):
        report = sample_report()
        report["test_cases"][-1]["id"] = report["test_cases"][0]["id"]
        self.assertTrue(any("each of the six required IDs exactly once" in error for error in validate_report(report, self.schema)))

    def test_not_run_template_cannot_claim_partial_results(self):
        report = sample_report()
        report["status"] = "not_run"
        report["tested_at"] = None
        report["surface"] = "not_run"
        report["account_tier"] = "not_run"
        report["tester_role"] = "not_assigned"
        report["source_set"] = []
        for case in report["test_cases"]:
            case["status"] = "not_run"
            case["evidence_ref"] = ""
            case["notes"] = ""
        self.assertEqual(validate_report(report, self.schema), [])


if __name__ == "__main__":
    unittest.main()
