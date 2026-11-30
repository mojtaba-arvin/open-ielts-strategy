import json
import os
import subprocess
import sys
import unittest
from pathlib import Path


ROOT = Path(__file__).resolve().parents[1]
SCRIPT = ROOT / "scripts" / "private_transcript_audit.py"
SECRET_NAME = "PRIVATE_TRANSCRIPT_1517"


class PrivateTranscriptAuditTests(unittest.TestCase):
    def run_audit(self, value=None):
        env = os.environ.copy()
        env.pop(SECRET_NAME, None)
        if value is not None:
            env[SECRET_NAME] = value
        return subprocess.run(
            [sys.executable, str(SCRIPT)],
            cwd=ROOT,
            env=env,
            text=True,
            capture_output=True,
            check=False,
        )

    def test_success_emits_only_aggregate_metadata(self):
        sentinel = "PRIVATE_SENTINEL_DO_NOT_LEAK_1517"
        result = self.run_audit(sentinel + " one two\n\nthree four")
        self.assertEqual(result.returncode, 0)
        self.assertNotIn(sentinel, result.stdout)
        self.assertNotIn(sentinel, result.stderr)
        payload = json.loads(result.stdout)
        self.assertEqual(payload["source_type"], "automatic_transcript")
        self.assertEqual(payload["asr_accuracy"], "unverified")
        self.assertEqual(payload["educational_assessment"], "not_performed")
        self.assertEqual(payload["word_count"], 5)
        self.assertNotIn("text", payload)
        self.assertNotIn("transcript", payload)

    def test_missing_secret_fails_with_generic_message(self):
        result = self.run_audit()
        self.assertEqual(result.returncode, 2)
        self.assertEqual(result.stdout, "")
        self.assertEqual(
            result.stderr.strip(),
            "Private transcript is unavailable; configure the repository secret.",
        )

    def test_failure_does_not_echo_secret_value(self):
        sentinel = "PRIVATE_SENTINEL_FAILURE_DO_NOT_LEAK_1517"
        result = self.run_audit(sentinel + (" x" * 500_000))
        self.assertEqual(result.returncode, 1)
        self.assertNotIn(sentinel, result.stdout + result.stderr)
        self.assertEqual(result.stderr.strip(), "Private transcript audit failed.")


if __name__ == "__main__":
    unittest.main()
