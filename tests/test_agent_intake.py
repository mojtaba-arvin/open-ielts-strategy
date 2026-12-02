import unittest

from open_ielts_strategy.agent_hooks import HookDispatcher
from open_ielts_strategy.agent_intake import TranscriptIntake


class TranscriptIntakeTests(unittest.TestCase):
    def test_single_message_is_complete_without_a_marker(self):
        intake = TranscriptIntake()
        intake.receive_chunk("private transcript text")
        self.assertTrue(intake.status.complete)
        intake.mark_segment_accounted(1)
        self.assertEqual(HookDispatcher().dispatch(intake.completion_event()).decision, "allow")

    def test_multi_message_input_waits_for_explicit_final_chunk(self):
        intake = TranscriptIntake()
        first = intake.receive_chunk("first private chunk", final=False)
        self.assertFalse(intake.status.complete)
        second = intake.receive_chunk("second private chunk", final=True)
        intake.mark_segment_accounted(first)
        report = HookDispatcher().dispatch(intake.completion_event())
        self.assertEqual(report.decision, "deny")
        intake.mark_segment_accounted(second)
        report = HookDispatcher().dispatch(intake.completion_event())
        self.assertEqual(report.decision, "allow")

    def test_multi_message_input_can_be_completed_by_caller(self):
        intake = TranscriptIntake()
        intake.receive_chunk("first private chunk", final=False)
        self.assertTrue(intake.mark_complete())
        self.assertTrue(intake.status.complete)

    def test_raw_text_is_not_retained(self):
        intake = TranscriptIntake()
        intake.receive_chunk("DO NOT STORE THIS PRIVATE TEXT")
        self.assertEqual(intake.status.chunk_count, 1)
        self.assertFalse(hasattr(intake, "text"))
        self.assertFalse(hasattr(intake, "chunks"))

    def test_cannot_receive_after_completion(self):
        intake = TranscriptIntake()
        intake.receive_chunk("chunk")
        with self.assertRaisesRegex(RuntimeError, "already complete"):
            intake.receive_chunk("late chunk")

    def test_invalid_chunk_number_is_rejected(self):
        intake = TranscriptIntake()
        with self.assertRaisesRegex(ValueError, "outside"):
            intake.mark_segment_accounted(1)


if __name__ == "__main__":
    unittest.main()
