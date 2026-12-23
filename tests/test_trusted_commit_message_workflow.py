import sys
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "scripts"))
from validate_trusted_pr_commit_messages import (  # noqa: E402
    build_check_run_payload,
    is_current_open_pr,
    select_pull_requests,
)


class TrustedCommitMessageWorkflowTests(unittest.TestCase):
    def test_non_pr_workflow_run_is_ignored(self):
        head_sha, numbers = select_pull_requests({"workflow_run": {"event": "push"}})
        self.assertEqual(head_sha, "")
        self.assertEqual(numbers, [])

    def test_pull_request_run_requires_exact_sha_and_associated_pr(self):
        with self.assertRaisesRegex(RuntimeError, "no associated PR"):
            select_pull_requests({
                "workflow_run": {
                    "event": "pull_request",
                    "head_sha": "a" * 40,
                    "pull_requests": [],
                }
            })

    def test_pull_request_refs_are_deduplicated(self):
        head_sha, numbers = select_pull_requests({
            "workflow_run": {
                "event": "pull_request",
                "head_sha": "a" * 40,
                "pull_requests": [{"number": 17}, {"number": 17}, {"number": 18}],
            }
        })
        self.assertEqual(head_sha, "a" * 40)
        self.assertEqual(numbers, [17, 18])

    def test_current_pr_must_be_open_on_exact_head_and_default_base(self):
        pull = {
            "state": "open",
            "head": {"sha": "a" * 40},
            "base": {"ref": "main"},
        }
        self.assertTrue(is_current_open_pr(pull, "a" * 40, "main"))
        self.assertFalse(is_current_open_pr(pull, "b" * 40, "main"))
        self.assertFalse(is_current_open_pr({**pull, "state": "closed"}, "a" * 40, "main"))
        self.assertFalse(is_current_open_pr({**pull, "base": {"ref": "release"}}, "a" * 40, "main"))

    def test_check_run_is_published_on_exact_pr_head(self):
        payload = build_check_run_payload(
            head_sha="a" * 40,
            conclusion="success",
            title="Commit messages accepted",
            summary="All commit subjects passed.",
            details_url="https://github.com/example/repo/actions/runs/123",
            external_id="trusted-commit-message:123:1:17",
        )
        self.assertEqual(payload["name"], "trusted-commit-message")
        self.assertEqual(payload["head_sha"], "a" * 40)
        self.assertEqual(payload["status"], "completed")
        self.assertEqual(payload["conclusion"], "success")
        self.assertIn("details_url", payload)
        self.assertIn("output", payload)

    def test_check_run_rejects_unknown_conclusion(self):
        with self.assertRaises(ValueError):
            build_check_run_payload(
                head_sha="a" * 40,
                conclusion="neutral",
                title="title",
                summary="summary",
                details_url="https://github.com/example/repo/actions/runs/123",
                external_id="test",
            )


if __name__ == "__main__":
    unittest.main()
