import re
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
WORKFLOWS = ROOT / ".github" / "workflows"

class WorkflowSecurityTests(unittest.TestCase):
    def test_all_external_actions_are_pinned_to_full_commit_sha(self):
        for path in sorted(WORKFLOWS.glob("*.yml")):
            for line_number, line in enumerate(path.read_text().splitlines(), 1):
                match = re.search(r"^\s*uses:\s*([^#\s]+)", line)
                if match:
                    reference = match.group(1).rsplit("@", 1)
                    self.assertEqual(len(reference), 2, f"{path}:{line_number} action is not pinned")
                    self.assertRegex(reference[1], r"^[0-9a-f]{40}$", f"{path}:{line_number} action must use a full commit SHA")

    def test_trusted_commit_message_workflow_uses_workflow_run_and_minimal_permissions(self):
        content = (WORKFLOWS / "trusted-commit-message.yml").read_text()
        self.assertIn("  workflow_run:", content)
        self.assertIn('workflows: ["CI"]', content)
        self.assertIn("types: [completed]", content)
        self.assertIn("permissions:\n  contents: read\n  pull-requests: read\n  checks: write", content)
        self.assertNotIn("pull_request_target", content)
        self.assertNotIn("contents: write", content)
        self.assertNotIn("pull-requests: write", content)
        self.assertNotIn("issues: write", content)
        self.assertIn("persist-credentials: false", content)
        self.assertIn("python scripts/validate_trusted_pr_commit_messages.py", content)

    def test_ci_commit_message_gate_is_a_required_validate_dependency(self):
        content = (WORKFLOWS / "ci.yml").read_text()
        self.assertIn("  commit-message-gate:", content)
        self.assertIn("    needs: [commit-message]", content)
        self.assertIn("  validate:", content)
        self.assertIn("    needs: [commit-message-gate]", content)
        self.assertIn("python scripts/check_commit_message_gate.py", content)
        self.assertIn("GH_TOKEN: ${{ secrets.GITHUB_TOKEN }}", content)
    def test_third_party_source_crawl_is_manual_only(self):
        content = (WORKFLOWS / "source-crawl.yml").read_text()
        self.assertRegex(content, r"(?m)^  workflow_dispatch\s*:")
        self.assertNotRegex(content, r"(?m)^  pull_request\s*:")
        self.assertNotRegex(content, r"(?m)^  schedule\s*:")

    def test_source_crawl_matrix_value_is_passed_through_environment(self):
        content = (WORKFLOWS / "source-crawl.yml").read_text()
        self.assertIn("SOURCE_ID: ${{ matrix.source_id }}", content)
        self.assertIn('--source-id "$SOURCE_ID"', content)
        self.assertNotIn('--source-id "${{ matrix.source_id }}"', content)


    def test_ci_exposes_exact_validate_job_on_every_pull_request(self):
        content = (WORKFLOWS / "ci.yml").read_text()
        self.assertIn("  pull_request:", content)
        self.assertIn("  validate:", content)
        self.assertIn("    timeout-minutes: 15", content)

    def test_ci_branch_name_gate_applies_to_human_prs_only(self):
        content = (WORKFLOWS / "ci.yml").read_text()
        self.assertIn("github.event.pull_request.user.login != 'dependabot[bot]'", content)
        self.assertIn("python scripts/validate_branch_name.py", content)

    def test_dependabot_branch_exception_does_not_weaken_commit_identity_policy(self):
        workflow = (WORKFLOWS / "ci.yml").read_text()
        policy = (ROOT / "docs" / "governance" / "branch-naming.md").read_text()
        identity = (WORKFLOWS / "commit-identity.yml").read_text()
        self.assertIn("github.event.pull_request.user.login != 'dependabot[bot]'", workflow)
        self.assertIn("validator itself and its regex remain unchanged", policy)
        self.assertIn("web-flow", policy)
        self.assertIn("check_commit_identity.py", identity)
    def test_core_and_runtime_fixture_workflows_do_not_receive_paid_secrets(self):
        ci = (WORKFLOWS / "ci.yml").read_text()
        runtime = (WORKFLOWS / "runtime-evaluation.yml").read_text()
        for secret in ("OPENAI_API_KEY", "JUDGE_API_KEY"):
            self.assertNotIn(secret, ci)
            self.assertNotIn(secret, runtime)
        self.assertNotIn("secrets.", runtime)

    def test_automated_runtime_workflow_is_fixture_only(self):
        content = (WORKFLOWS / "runtime-evaluation.yml").read_text()
        self.assertIn('echo "value=mock" >> "$GITHUB_OUTPUT"', content)
        self.assertIn('echo "budget=0" >> "$GITHUB_OUTPUT"', content)
        self.assertIn("All GitHub Actions triggers are fixture-only", content)

    def test_judge_credentials_are_gated_to_explicit_live_dispatch(self):
        content = (WORKFLOWS / "judge-calibration.yml").read_text()
        self.assertIn("github.event_name == 'workflow_dispatch' && inputs.live == true && secrets.JUDGE_API_KEY || ''", content)
        self.assertIn("github.event_name == 'workflow_dispatch' && needs.calibration_validation.outputs.live == 'true' && secrets.JUDGE_API_KEY || ''", content)
        self.assertIn("github.event_name == 'workflow_dispatch' && needs.calibration_validation.outputs.live == 'true' && secrets.GITHUB_TOKEN || ''", content)

    def test_release_gate_has_manual_candidate_preflight_and_tag_audit(self):
        content = (WORKFLOWS / "release.yml").read_text()
        self.assertRegex(content, r"(?m)^  push:\n    tags:")
        self.assertRegex(content, r"(?m)^  workflow_dispatch:")
        self.assertIn("RELEASE_TAG", content)
        self.assertIn("python scripts/validate_release.py", content)

    def test_runtime_concurrency_policy_matches_cost_documentation(self):
        runtime = (WORKFLOWS / "runtime-evaluation.yml").read_text()
        judge = (WORKFLOWS / "judge-calibration.yml").read_text()
        docs = (ROOT / "docs" / "governance" / "ci-cost-controls.md").read_text()
        self.assertIn("cancel-in-progress: true", runtime)
        self.assertIn("cancel-in-progress: false", judge)
        self.assertIn("Runtime evaluation workflow uses `cancel-in-progress: true`", docs)
        self.assertIn("Judge calibration uses `cancel-in-progress: false`", docs)

    def test_core_workflows_declare_explicit_permissions(self):
        for name in ("ci.yml", "runtime-evaluation.yml", "judge-calibration.yml", "nightly.yml", "source-crawl.yml"):
            content = (WORKFLOWS / name).read_text()
            self.assertRegex(content, r"(?m)^permissions:\s*$", name)


    def test_legacy_single_input_transcript_workflows_are_retired(self):
        self.assertFalse((WORKFLOWS / "private-transcript-audit.yml").exists())
        self.assertFalse((WORKFLOWS / "private-transcript-ollama-extraction.yml").exists())
        docs = (ROOT / "docs" / "knowledge" / "private-transcript-extraction.md").read_text()
        self.assertIn("one transcript per invocation", docs)
        self.assertIn("Resumable batch utility", docs)
        self.assertIn("local private source directory", docs)
        self.assertIn("Git blob SHAs", docs)
        self.assertIn("does not modify the private manifest", docs)
        batch = (ROOT / "scripts" / "private_transcript_batch_extract.py").read_text()
        self.assertIn("127.0.0.1:11434/api/generate", batch)
        self.assertIn("_validate_local_endpoint", batch)
        self.assertIn('parsed.hostname not in {"127.0.0.1", "localhost", "::1"}', batch)
        self.assertIn("_git_blob_sha", batch)
        self.assertIn("claim_eligible", batch)
        self.assertIn("not_approved", batch)
        self.assertNotIn("GITHUB_TOKEN", batch)
        self.assertNotIn("github.com", batch)
        self.assertNotIn("PRIVATE_TRANSCRIPT_ARTIFACT_KEY", docs)
        self.assertNotIn("workflow_dispatch", docs)
        for path in WORKFLOWS.glob("*.yml"):
            self.assertNotIn("PRIVATE_TRANSCRIPT_1517", path.read_text(), path.name)

    def test_private_transcript_skill_allows_ciphertext_only_with_independent_key(self):
        skill = (ROOT / "skills" / "private-transcript-learning" / "SKILL.md").read_text()
        self.assertIn("ciphertext", skill)
        self.assertIn("256-bit", skill)
        self.assertIn("fails closed", skill)
        self.assertIn("Never put source or derived plaintext", skill)

    def test_nightly_installs_shared_test_dependencies(self):
        content = (WORKFLOWS / "nightly.yml").read_text()
        install = "python -m pip install '.[http-mcp,redis-rate-limit,documents,schema-validation,test]'"
        self.assertIn(install, content)
        self.assertLess(content.index(install), content.index("python -m unittest discover -s tests -v"))


if __name__ == "__main__":
    unittest.main()
