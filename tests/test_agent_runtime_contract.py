import json
import unittest
from pathlib import Path

from open_ielts_strategy.agent_hooks import HookDispatcher, HookEvent
from open_ielts_strategy.agent_intake import TranscriptIntake

ROOT = Path(__file__).resolve().parents[1]


class AgentRuntimeContractTests(unittest.TestCase):
    def test_single_message_is_complete_without_a_marker(self):
        intake = TranscriptIntake()
        intake.receive_chunk("complete transcript")
        intake.mark_segment_accounted(1)
        self.assertEqual(HookDispatcher().dispatch(intake.completion_event()).decision, "allow")

    def test_explicit_multi_part_input_is_not_complete_until_final_chunk(self):
        intake = TranscriptIntake()
        intake.receive_chunk("part one", final=False)
        report = HookDispatcher().dispatch(intake.completion_event())
        self.assertNotEqual(report.decision, "allow")
        intake.receive_chunk("part two", final=True)
        intake.mark_segment_accounted(1)
        intake.mark_segment_accounted(2)
        self.assertEqual(HookDispatcher().dispatch(intake.completion_event()).decision, "allow")

    def test_publication_requires_three_independent_approvals(self):
        dispatcher = HookDispatcher()
        facts = {
            "human_content_approved": True,
            "rights_approved": True,
            "leakage_scan_passed": False,
        }
        self.assertEqual(dispatcher.dispatch(HookEvent("before_publish", facts)).decision, "deny")

    def test_routing_config_is_not_empty_and_has_no_unregistered_ids(self):
        lock = json.loads((ROOT / "skills.lock").read_text(encoding="utf-8"))
        routing = json.loads((ROOT / "skills/routing.json").read_text(encoding="utf-8"))
        names = {entry["name"] for entry in lock["skills"]}
        self.assertEqual({entry["skill"] for entry in routing["routes"]}, names)


if __name__ == "__main__":
    unittest.main()
