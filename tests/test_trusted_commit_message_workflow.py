import sys
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "scripts"))
from validate_trusted_pr_commit_messages import (  # noqa: E402
    build_check_run_payload,
    is_current_open_pr,
    matching_open_prs,
    select_pull_request_head,
    validate_check_run_response,
)


class TrustedCommitMessageWorkflowTests(unittest.TestCase):
    def test_non_pr_workflow_run_is_ignored(self):
        head_sha = select_pull_request_head({"workflow_run": {"event": "push"}})
        self.assertEqual(head_sha, "")

    def test_pull_request_run_requires_exact_sha(self):
        with self.assertRaisesRegex(RuntimeError, "no valid PR head SHA"):
            select_pull_request_head({"workflow_run": {"event": "pull_request"}})
        self.assertEqual(
            select_pull_request_head({"workflow_run": {"event": "pull_request", "head_sha": "a" * 40}}),
            "a" * 40,
        )

    def test_current_pr_must_be_open_on_exact_head_and_default_base(self):
        pull = {
            "number": 17,
            "state": "open",
            "head": {"sha": "a" * 40},
            "base": {"ref": "main"},
        }
        self.assertTrue(is_current_open_pr(pull, "a" * 40, "main"))
        self.assertFalse(is_current_open_pr(pull, "b" * 40, "main"))
        self.assertFalse(is_current_open_pr({**pull, "state": "closed"}, "a" * 40, "main"))
        self.assertFalse(is_current_open_pr({**pull, "base": {"ref": "release"}}, "a" * 40, "main"))

    def test_commit_association_filters_stale_closed_and_non_default_base_prs(self):
        expected = "a" * 40
        pulls = [
            {"number": 17, "state": "open", "head": {"sha": expected}, "base": {"ref": "main"}},
            {"number": 18, "state": "open", "head": {"sha": "b" * 40}, "base": {"ref": "main"}},
            {"number": 19, "state": "closed", "head": {"sha": expected}, "base": {"ref": "main"}},
            {"number": 20, "state": "open", "head": {"sha": expected}, "base": {"ref": "release"}},
        ]
        self.assertEqual([p["number"] for p in matching_open_prs(pulls, expected, "main")], [17])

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


    def test_malformed_pr_association_metadata_fails_closed(self):
        malformed = [
            {"state": "open", "head": {"sha": "a" * 40}, "base": {"ref": "main"}},
            {"number": 17, "state": [], "head": {"sha": "a" * 40}, "base": {"ref": "main"}},
            {"number": 17, "state": "open", "head": {}, "base": {"ref": "main"}},
            {"number": 17, "state": "open", "head": {"sha": "not-a-sha"}, "base": {"ref": "main"}},
            {"number": 17, "state": "open", "head": {"sha": "a" * 40}, "base": {}},
        ]
        for pull in malformed:
            with self.subTest(pull=pull), self.assertRaises(RuntimeError):
                matching_open_prs([pull], "a" * 40, "main")

    def test_duplicate_pr_associations_fail_closed(self):
        pull = {"number": 17, "state": "open", "head": {"sha": "a" * 40}, "base": {"ref": "main"}}
        with self.assertRaisesRegex(RuntimeError, "duplicate PR association"):
            matching_open_prs([pull, pull], "a" * 40, "main")

    def test_check_run_response_must_match_exact_head_and_conclusion(self):
        valid = {
            "name": "trusted-commit-message",
            "head_sha": "a" * 40,
            "status": "completed",
            "conclusion": "success",
        }
        self.assertIs(validate_check_run_response(valid, "a" * 40, "success"), valid)
        for response in (
            {**valid, "head_sha": "b" * 40},
            {**valid, "name": "other-check"},
            {**valid, "conclusion": "failure"},
            {**valid, "status": "in_progress"},
        ):
            with self.subTest(response=response), self.assertRaises(RuntimeError):
                validate_check_run_response(response, "a" * 40, "success")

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
