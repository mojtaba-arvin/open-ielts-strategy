import shutil
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "scripts"))
from check_commit_message import CommitMessageError, validate_message
from check_pr_commit_messages import audit_pull_request, collect_commits
from install_commit_msg_hook import install_hook
from check_commit_message_gate import gate_succeeds

class CommitMessageGateTests(unittest.TestCase):
    def test_gate_propagates_failure_and_skips_only_non_pr_events(self):
        self.assertTrue(gate_succeeds("pull_request", "success"))
        for result in ("failure", "cancelled", "skipped", "timed_out", "neutral"):
            with self.subTest(result=result):
                self.assertFalse(gate_succeeds("pull_request", result))
        self.assertTrue(gate_succeeds("push", "skipped"))
        self.assertTrue(gate_succeeds("workflow_dispatch", "skipped"))


class CommitMessageTests(unittest.TestCase):
    def test_valid_headers(self):
        for message in (
            "feat(practice): add speaking practice workflow",
            "fix(retrieval): handle empty search results",
            "security(import): reject duplicate archive members",
            "docs: clarify the API boundary",
            "style(git): format validator imports",
            "chore(git): record generated PR suffix (#174)",
            "fix(recovery): require explicit UTC manifest timestamps",
            "test(recovery): require active DB for destructive pruning",
            "docs(notebooklm): add NotebookLM learner guide",
            "docs: include HTML source metadata",
            "fix(import): escape metadata in HTML attributes",
            "fix(import): reject unsafe ZIP archive paths",
            "fix(ci): resolve PRs from the exact workflow head",
        ):
            with self.subTest(message=message):
                validate_message(message)

    def test_rejects_bad_types_case_scope_spacing_and_punctuation(self):
        invalid = (
            "update: improve things", "Feat(api): add a feature", "fix(api): Add a feature",
            "feat(Practice): add workflow", "feat(two words): add workflow",
            "feat(api):  add workflow", "feat(api): add workflow.", "feat(api): add workflow. (#174)",
            "feat(api):", "feat(api): add workflow (#0)",
        )
        for message in invalid:
            with self.subTest(message=message), self.assertRaises(CommitMessageError):
                validate_message(message)

    def test_rejects_overlong_subject(self):
        with self.assertRaises(CommitMessageError):
            validate_message("docs: " + ("a" * 95))

    def test_breaking_change_requires_marker_and_nonempty_footer(self):
        validate_message("feat(api)!: remove old field\n\nBREAKING CHANGE: clients must use new_field")
        for message in (
            "feat(api)!: remove old field",
            "feat(api): remove old field\n\nBREAKING CHANGE: clients must use new_field",
            "feat(api)!: remove old field\n\nBREAKING CHANGE:",
            "feat(api)!: remove old field\nBREAKING CHANGE: migration required",
        ):
            with self.subTest(message=message), self.assertRaises(CommitMessageError):
                validate_message(message)

    def test_pr_title_does_not_accept_generated_suffix(self):
        with self.assertRaises(CommitMessageError):
            validate_message("feat(api): add endpoint (#174)", allow_pr_suffix=False)

    def test_empty_input_is_rejected(self):
        for message in ("", "  ", "\n"):
            with self.subTest(message=message), self.assertRaises(CommitMessageError):
                validate_message(message)

class PullRequestPaginationTests(unittest.TestCase):
    @staticmethod
    def commit(sha, message, parents=None):
        if parents is None:
            parents = [{"sha": "p" * 40}]
        return {"sha": sha, "commit": {"message": message}, "parents": parents}

    def test_collects_all_pages(self):
        calls = []
        first = [self.commit(f"{i:040x}", "feat(api): add first page") for i in range(100)]
        second = [self.commit("b" * 40, "fix(api): fix last page")]
        def fetch(page):
            calls.append(page)
            return {1: first, 2: second}[page]
        self.assertEqual(len(collect_commits(fetch)), 101)
        self.assertEqual(calls, [1, 2])

    def test_fails_closed_on_missing_commit_parent_metadata_or_api_error(self):
        with self.assertRaises(RuntimeError):
            collect_commits(lambda page: [{"sha": "a" * 40, "commit": {}}])
        with self.assertRaisesRegex(RuntimeError, "parent metadata"):
            collect_commits(lambda page: [{"sha": "a" * 40, "commit": {"message": "feat(api): valid commit"}}])
        def failed(_page):
            raise OSError("API unavailable")
        with self.assertRaises(OSError):
            collect_commits(failed)

    def test_invalid_non_head_commit_fails_the_pr(self):
        commits = [self.commit(f"{i:040x}", "feat(api): valid commit") for i in range(100)]
        commits[17] = self.commit("f" * 40, "Fix(api): invalid non-head commit")
        commits[99] = self.commit("e" * 40, "feat(api): valid head commit")
        calls = []
        def fetch(page):
            calls.append(page)
            return commits if page == 1 else []
        errors = audit_pull_request("feat(api): valid PR title", fetch)
        self.assertEqual(calls, [1, 2])
        self.assertEqual(len(errors), 1)
        self.assertIn("invalid non-head commit", errors[0])

    def test_actual_merge_commit_is_exempt_but_single_parent_commit_is_not(self):
        merge = self.commit(
            "c" * 40,
            "merge(main): generated integration metadata",
            parents=[{"sha": "a" * 40}, {"sha": "b" * 40}],
        )
        errors = audit_pull_request("feat(api): valid PR title", lambda page: [merge])
        self.assertEqual(errors, [])
        ordinary = self.commit("d" * 40, "merge(main): generated integration metadata")
        errors = audit_pull_request("feat(api): valid PR title", lambda page: [ordinary])
        self.assertEqual(len(errors), 1)
        self.assertIn("generated integration metadata", errors[0])

    def test_invalid_title_fails_even_when_commits_are_valid(self):
        errors = audit_pull_request("Add a new endpoint", lambda page: [self.commit("a" * 40, "feat(api): valid commit")])
        self.assertEqual(len(errors), 1)
        self.assertIn("PR title rejected", errors[0])

class CommitMsgHookTests(unittest.TestCase):
    def test_hook_rejects_invalid_and_accepts_valid_commit(self):
        root = Path(tempfile.mkdtemp())
        self.addCleanup(shutil.rmtree, root, ignore_errors=True)
        subprocess.run(["git", "init", "-q", str(root)], check=True)
        subprocess.run(["git", "-C", str(root), "config", "user.name", "Test User"], check=True)
        subprocess.run(["git", "-C", str(root), "config", "user.email", "test@example.com"], check=True)
        scripts = root / "scripts"
        (scripts / "hooks").mkdir(parents=True)
        source = Path(__file__).resolve().parents[1] / "scripts"
        shutil.copy(source / "check_commit_message.py", scripts / "check_commit_message.py")
        shutil.copy(source / "hooks" / "commit-msg", scripts / "hooks" / "commit-msg")
        hook_path = install_hook(root)
        self.assertTrue(hook_path.stat().st_mode & 0o111)
        (root / "fixture.txt").write_text("fixture", encoding="utf-8")
        subprocess.run(["git", "-C", str(root), "add", "fixture.txt"], check=True)
        bad = subprocess.run(["git", "-C", str(root), "commit", "-m", "bad message"], capture_output=True, text=True)
        self.assertNotEqual(bad.returncode, 0)
        good = subprocess.run(["git", "-C", str(root), "commit", "-m", "docs: add hook fixture"], capture_output=True, text=True)
        self.assertEqual(good.returncode, 0, good.stderr)

    def test_custom_hook_is_not_overwritten(self):
        root = Path(tempfile.mkdtemp())
        self.addCleanup(shutil.rmtree, root, ignore_errors=True)
        subprocess.run(["git", "init", "-q", str(root)], check=True)
        scripts = root / "scripts"
        (scripts / "hooks").mkdir(parents=True)
        source = Path(__file__).resolve().parents[1] / "scripts" / "hooks" / "commit-msg"
        shutil.copy(source, scripts / "hooks" / "commit-msg")
        custom = root / ".git" / "hooks" / "commit-msg"
        custom.write_text("#!/bin/sh\necho custom\n", encoding="utf-8")
        with self.assertRaises(FileExistsError):
            install_hook(root)
        self.assertEqual(custom.read_text(encoding="utf-8"), "#!/bin/sh\necho custom\n")

if __name__ == "__main__":
    unittest.main()
