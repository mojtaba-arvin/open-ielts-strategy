"""Tests for the canonical human branch-name contract."""
import contextlib
import io
import unittest

from scripts.validate_branch_name import is_valid_branch_name, main


class BranchNamePolicyTests(unittest.TestCase):
    def test_main_is_the_only_exception(self):
        self.assertTrue(is_valid_branch_name("main"))

    def test_every_allowed_type_accepts_issue_linked_slug(self):
        for prefix in (
            "feat", "fix", "test", "docs", "refactor", "perf",
            "ci", "build", "chore", "audit", "quality",
        ):
            with self.subTest(prefix=prefix):
                self.assertTrue(
                    is_valid_branch_name(f"{prefix}/issue-123-valid-slug")
                )

    def test_malformed_names_are_rejected(self):
        invalid = (
            "master", "develop", "feature/issue-1-name", "agent/issue-1-name",
            "work/1-name", "release/issue-1-name", "dependabot/issue-1-name",
            "feat/name", "feat/issue-name", "feat/issue-0-name",
            "feat/issue-1", "feat/issue-1-", "feat/issue-1-Upper",
            "feat/issue-1-name_with_underscore", "feat/issue-1--name",
            "feat/issue-1/-name", "feat/issue-1-name/", "feat/issue-1-name/extra",
            " feat/issue-1-name", "feat/issue-1-name ", "feat/issue-1-name\n",
            "feat//issue-1-name", "feat/issue-1-name\n",
            "perf/issue-undefined-ci-cost-optimization",
        )
        for name in invalid:
            with self.subTest(name=repr(name)):
                self.assertFalse(is_valid_branch_name(name))

    def test_cli_exit_codes_and_diagnostic(self):
        with contextlib.redirect_stdout(io.StringIO()):
            self.assertEqual(main_for("fix/issue-42-reject-invalid-input"), 0)
        error = io.StringIO()
        with contextlib.redirect_stderr(error):
            self.assertEqual(main_for("agent/issue-42-task"), 1)
        self.assertIn("invalid branch name", error.getvalue())


def main_for(name):
    import sys
    old_argv = sys.argv
    try:
        sys.argv = ["validate_branch_name.py", name]
        return main()
    finally:
        sys.argv = old_argv


if __name__ == "__main__":
    unittest.main()
