import contextlib
import io
import json
import os
import tempfile
import unittest
from pathlib import Path

from scripts.private_transcript_extract import _safe_exception_chain, main
from open_ielts_strategy.semantic_extraction import ExtractionError


SECRET_NAME = "PRIVATE_TRANSCRIPT_1517"


class ExactSpanProvider:
    def extract(self, source_text):
        return {
            "summary": "Candidate summary.",
            "items": [{
                "kind": "recommendation",
                "text": source_text,
                "start_char": 0,
                "end_char": len(source_text),
                "topic_tags": ["speaking"],
                "rationale": "Exact source span; review required.",
            }],
        }


class PrivateTranscriptExtractTests(unittest.TestCase):
    def invoke(self, transcript, output, provider_factory):
        stdout = io.StringIO()
        stderr = io.StringIO()
        env = os.environ.copy()
        env.pop(SECRET_NAME, None)
        if transcript is not None:
            env[SECRET_NAME] = transcript
        with contextlib.redirect_stdout(stdout), contextlib.redirect_stderr(stderr):
            code = main(
                ["--model", "local-test-model", "--output", str(output)],
                environ=env,
                provider_factory=provider_factory,
            )
        return code, stdout.getvalue(), stderr.getvalue()

    def test_success_exports_private_candidates_without_console_source_text(self):
        sentinel = "PRIVATE_EXTRACT_SENTINEL_DO_NOT_LOG"
        with tempfile.TemporaryDirectory() as directory:
            os.chmod(directory, 0o755)
            output = Path(directory) / "private-candidates.json"
            code, stdout, stderr = self.invoke(
                sentinel + " synthetic words",
                output,
                lambda *args, **kwargs: ExactSpanProvider(),
            )
            self.assertEqual(code, 0)
            self.assertNotIn(sentinel, stdout)
            self.assertNotIn(sentinel, stderr)
            self.assertTrue(output.is_file())
            self.assertEqual(output.stat().st_mode & 0o777, 0o600)
            self.assertEqual(Path(directory).stat().st_mode & 0o777, 0o755)
            payload = json.loads(output.read_text(encoding="utf-8"))
            self.assertEqual(payload["candidate_count"], 1)
            self.assertFalse(payload["claim_eligible"])
            self.assertEqual(payload["publication_status"], "not_approved")

    def test_model_failure_does_not_echo_source_text(self):
        sentinel = "PRIVATE_EXTRACT_FAILURE_SENTINEL"

        class FailingProvider:
            def extract(self, source_text):
                raise RuntimeError("model diagnostic " + sentinel + source_text)

        with tempfile.TemporaryDirectory() as directory:
            output = Path(directory) / "should-not-exist.json"
            code, stdout, stderr = self.invoke(
                sentinel,
                output,
                lambda *args, **kwargs: FailingProvider(),
            )
            self.assertEqual(code, 1)
            self.assertNotIn(sentinel, stdout)
            self.assertNotIn(sentinel, stderr)
            self.assertIn("stage=model_extraction", stderr)
            self.assertIn("error_chain=RuntimeError", stderr)
            self.assertNotIn("model diagnostic", stderr)
            self.assertFalse(output.exists())

    def test_safe_diagnostic_code_is_reported_without_exception_message(self):
        sentinel = "PRIVATE_DIAGNOSTIC_SENTINEL"
        error = ExtractionError(
            "model response included " + sentinel,
            diagnostic_code="quote_not_found",
        )
        rendered = _safe_exception_chain(error)
        self.assertEqual(rendered, "ExtractionError[quote_not_found]")
        self.assertNotIn(sentinel, rendered)

    def test_untrusted_diagnostic_code_is_not_reported(self):
        error = ExtractionError("private message", diagnostic_code="secret value")
        self.assertEqual(_safe_exception_chain(error), "ExtractionError")

    def test_missing_local_input_fails_without_output(self):
        with tempfile.TemporaryDirectory() as directory:
            output = Path(directory) / "should-not-exist.json"
            code, stdout, stderr = self.invoke(
                None, output, lambda *args, **kwargs: ExactSpanProvider()
            )
            self.assertEqual(code, 2)
            self.assertEqual(stdout, "")
            self.assertNotIn("PRIVATE_TRANSCRIPT", stderr)
            self.assertFalse(output.exists())


if __name__ == "__main__":
    unittest.main()
