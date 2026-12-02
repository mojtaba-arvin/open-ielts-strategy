import unittest
from pathlib import Path

from open_ielts_strategy.agent_hooks import HookBlocked
from open_ielts_strategy.agent_intake import COMPLETION_MARKER, TranscriptIntake
from open_ielts_strategy.agent_lifecycle import AgentLifecycle, ExtractionBlocked

ROOT = Path(__file__).resolve().parents[1]


def valid_item():
    return {
        "id": "sample.item", "title": "Sample", "principle": "One useful principle.",
        "explanation": "A self-contained explanation.", "knowledge_type": "principle",
        "skills": ["speaking"], "topics": ["fluency"], "evidence_status": "source_says",
        "applicability": {"when_to_use": [], "steps": [], "when_not_to_use": []},
        "limitations": [], "original_assets": {},
        "source_ref": {"source_id": "private-test-source"},
        "confidence": "medium", "review_status": "needs_review",
    }


class AgentLifecycleTests(unittest.TestCase):
    def setUp(self):
        self.lifecycle = AgentLifecycle()
        self.schema = ROOT / "schemas" / "private-knowledge-item.schema.json"

    def test_execution_gate_requires_all_security_facts(self):
        with self.assertRaises(HookBlocked):
            self.lifecycle.before_execute(
                input_available=True, permissions_valid=True,
                prompt_injection_isolated=False,
            )

    def test_transcript_completion_is_enforced(self):
        intake = TranscriptIntake()
        intake.receive_chunk("segment")
        with self.assertRaises(HookBlocked):
            self.lifecycle.after_segment(intake)
        intake.mark_complete(COMPLETION_MARKER)
        intake.mark_segment_accounted(1)
        self.assertTrue(self.lifecycle.after_segment(intake).allowed)

    def test_extraction_schema_and_attestations_are_enforced(self):
        errors, report = self.lifecycle.after_extract(
            [valid_item()], self.schema, provenance_valid=True,
            coverage_reported=True, atomicity_reviewed=True,
        )
        self.assertEqual(errors, [])
        self.assertTrue(report.allowed)

    def test_invalid_extraction_returns_diagnostics_and_blocks(self):
        with self.assertRaises(ExtractionBlocked) as caught:
            self.lifecycle.after_extract(
                [{"id": "broken"}], self.schema, provenance_valid=True,
                coverage_reported=True, atomicity_reviewed=True,
            )
        self.assertTrue(caught.exception.errors)

    def test_publication_requires_separate_approvals(self):
        with self.assertRaises(HookBlocked):
            self.lifecycle.before_publish(
                human_content_approved=True, rights_approved=False,
                leakage_scan_passed=True,
            )


if __name__ == "__main__":
    unittest.main()
