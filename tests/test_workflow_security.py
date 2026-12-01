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

    def test_trusted_pull_request_target_workflow_is_read_only(self):
        content = (WORKFLOWS / "commit-message.yml").read_text()
        self.assertIn("  pull_request_target:", content)
        self.assertIn("permissions:\n  contents: read", content)
        self.assertNotIn("contents: write", content)
        self.assertIn("GH_TOKEN: ${{ github.token }}", content)
        self.assertIn("BASE_SHA: ${{ github.event.pull_request.base.sha }}", content)
        self.assertIn('git -C "$RUNNER_TEMP/policy" fetch --depth 1 origin "$BASE_SHA"', content)
        self.assertIn('python "$RUNNER_TEMP/policy/scripts/check_pr_commit_messages.py"', content)
        self.assertNotIn("actions/checkout", content)
        self.assertNotIn("secrets.", content)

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
        docs = (ROOT / "docs" / "ci-cost-controls.md").read_text()
        self.assertIn("cancel-in-progress: true", runtime)
        self.assertIn("cancel-in-progress: false", judge)
        self.assertIn("Runtime evaluation workflow uses `cancel-in-progress: true`", docs)
        self.assertIn("Judge calibration uses `cancel-in-progress: false`", docs)

    def test_core_workflows_declare_explicit_permissions(self):
        for name in ("ci.yml", "runtime-evaluation.yml", "judge-calibration.yml", "nightly.yml", "source-crawl.yml"):
            content = (WORKFLOWS / name).read_text()
            self.assertRegex(content, r"(?m)^permissions:\s*$", name)


    def test_private_transcript_secret_is_scoped_to_manual_workflow(self):
        private = (WORKFLOWS / "private-transcript-audit.yml").read_text()
        self.assertRegex(private, r"(?m)^  workflow_dispatch:\s*$")
        self.assertNotRegex(private, r"(?m)^  (pull_request|push|schedule):")
        self.assertIn("PRIVATE_TRANSCRIPT_1517: ${{ secrets.PRIVATE_TRANSCRIPT_1517 }}", private)
        self.assertIn("python scripts/private_transcript_audit.py", private)
        self.assertNotIn("upload-artifact", private)
        self.assertNotIn("actions/cache", private)
        extraction = (WORKFLOWS / "private-transcript-ollama-extraction.yml").read_text()
        self.assertRegex(extraction, r"(?m)^  push:\s*$")
        self.assertRegex(extraction, r"(?m)^      - main\s*$")
        self.assertNotRegex(extraction, r"(?m)^  (pull_request|pull_request_target|schedule):")
        self.assertIn("PRIVATE_TRANSCRIPT_1517", extraction)
        for path in WORKFLOWS.glob("*.yml"):
            if path.name not in {"private-transcript-audit.yml", "private-transcript-ollama-extraction.yml"}:
                self.assertNotIn("PRIVATE_TRANSCRIPT_1517", path.read_text(), path.name)

    def test_private_transcript_artifact_uses_an_independent_random_key(self):
        extraction = (WORKFLOWS / "private-transcript-ollama-extraction.yml").read_text()
        self.assertIn("artifact_key_secret_name:", extraction)
        self.assertIn("PRIVATE_TRANSCRIPT_ARTIFACT_KEY", extraction)
        self.assertIn("ARTIFACT_KEY: ${{ secrets[inputs.artifact_key_secret_name || 'PRIVATE_TRANSCRIPT_ARTIFACT_KEY'] }}", extraction)
        self.assertIn("=~ ^[0-9a-f]{64}$", extraction)
        self.assertIn("Validate selected secret names", extraction)
        self.assertIn("Encrypt candidates using the independent artifact key", extraction)
        encryption = extraction.split("      - name: Encrypt candidates using the independent artifact key", 1)[1].split(
            "      - name: Store encrypted extraction artifact", 1
        )[0]
        self.assertNotIn("PRIVATE_TRANSCRIPT_1517", encryption)
        self.assertNotIn("sha256sum", encryption)
        self.assertIn("retention-days: 1", extraction)
        preflight = extraction.split("      - name: Validate selected secret names", 1)[1].split(
            "      - name: Validate private transcript metadata", 1
        )[0]
        self.assertIn("ARTIFACT_KEY", preflight)
        self.assertIn("=~ ^[0-9a-f]{64}$", preflight)
        self.assertLess(
            extraction.index("Validate selected secret names"),
            extraction.index("Install and start Ollama"),
        )
        artifact_step = extraction.split("      - name: Store encrypted extraction artifact", 1)[1].split(
            "      - name: Publish non-sensitive run summary", 1
        )[0]
        self.assertIn("/tmp/private-transcript-candidates.json.gpg", artifact_step)
        self.assertNotIn("/tmp/private-transcript-candidates.json\n", artifact_step)

    def test_private_transcript_skill_allows_ciphertext_only_with_independent_key(self):
        skill = (ROOT / "skills" / "private-transcript-learning" / "SKILL.md").read_text()
        self.assertIn("ciphertext", skill)
        self.assertIn("256-bit", skill)
        self.assertIn("fails closed", skill)
        self.assertIn("Never put source or derived plaintext", skill)

    def test_private_transcript_workflow_has_read_only_permissions(self):
        private = (WORKFLOWS / "private-transcript-audit.yml").read_text()
        self.assertIn("permissions:", private)
        self.assertIn("contents: read", private)
        self.assertNotIn("contents: write", private)

    def test_nightly_installs_shared_test_dependencies(self):
        content = (WORKFLOWS / "nightly.yml").read_text()
        install = "python -m pip install '.[http-mcp,redis-rate-limit,documents,schema-validation,test]'"
        self.assertIn(install, content)
        self.assertLess(content.index(install), content.index("python -m unittest discover -s tests -v"))


if __name__ == "__main__":
    unittest.main()
