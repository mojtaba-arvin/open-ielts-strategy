import unittest

from open_ielts_strategy.agent_hooks import HookDispatcher
from open_ielts_strategy.agent_intake import COMPLETION_MARKER, TranscriptIntake


class TranscriptIntakeTests(unittest.TestCase):
    def test_completion_requires_exact_marker(self):
        intake = TranscriptIntake()
        intake.receive_chunk("private transcript text")
        self.assertFalse(intake.mark_complete("end"))
        self.assertFalse(intake.status.complete)
        self.assertTrue(intake.mark_complete(COMPLETION_MARKER))

    def test_completion_gate_waits_for_all_chunks_to_be_accounted(self):
        intake = TranscriptIntake()
        first = intake.receive_chunk("first private chunk")
        second = intake.receive_chunk("second private chunk")
        intake.mark_complete(COMPLETION_MARKER)
        intake.mark_segment_accounted(first)
        report = HookDispatcher().dispatch(intake.completion_event())
        self.assertEqual(report.decision, "deny")
        intake.mark_segment_accounted(second)
        report = HookDispatcher().dispatch(intake.completion_event())
        self.assertEqual(report.decision, "allow")

    def test_raw_text_is_not_retained(self):
        intake = TranscriptIntake()
        intake.receive_chunk("DO NOT STORE THIS PRIVATE TEXT")
        self.assertEqual(intake.status.chunk_count, 1)
        self.assertFalse(hasattr(intake, "text"))
        self.assertFalse(hasattr(intake, "chunks"))

    def test_cannot_receive_after_completion(self):
        intake = TranscriptIntake()
        intake.receive_chunk("chunk")
        intake.mark_complete(COMPLETION_MARKER)
        with self.assertRaisesRegex(RuntimeError, "already complete"):
            intake.receive_chunk("late chunk")

    def test_invalid_chunk_number_is_rejected(self):
        intake = TranscriptIntake()
        with self.assertRaisesRegex(ValueError, "outside"):
            intake.mark_segment_accounted(1)


if __name__ == "__main__":
    unittest.main()
