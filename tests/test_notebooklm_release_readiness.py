import json
import tempfile
import unittest
from pathlib import Path

from scripts.notebooklm.check_release_readiness import ReleaseReadinessError, release_is_ready


class NotebookLMReleaseReadinessTests(unittest.TestCase):
    def test_empty_repository_is_a_successful_noop(self):
        with tempfile.TemporaryDirectory() as temporary:
            self.assertFalse(release_is_ready(Path(temporary)))

    def test_edition_without_packs_is_rejected(self):
        with tempfile.TemporaryDirectory() as temporary:
            root = Path(temporary)
            edition = root / "notebooklm/edition.json"
            edition.parent.mkdir(parents=True)
            edition.write_text(json.dumps({"packs": ["writing"]}), encoding="utf-8")
            with self.assertRaisesRegex(ReleaseReadinessError, "no Pack manifests"):
                release_is_ready(root)

    def test_pack_without_edition_is_rejected(self):
        with tempfile.TemporaryDirectory() as temporary:
            root = Path(temporary)
            pack = root / "notebooklm/packs/writing/pack.json"
            pack.parent.mkdir(parents=True)
            pack.write_text("{}", encoding="utf-8")
            with self.assertRaisesRegex(ReleaseReadinessError, "edition.json is missing"):
                release_is_ready(root)

    def test_complete_edition_and_pack_registry_is_ready(self):
        with tempfile.TemporaryDirectory() as temporary:
            root = Path(temporary)
            edition = root / "notebooklm/edition.json"
            pack = root / "notebooklm/packs/writing/pack.json"
            edition.parent.mkdir(parents=True)
            pack.parent.mkdir(parents=True)
            edition.write_text(json.dumps({"packs": ["writing"]}), encoding="utf-8")
            pack.write_text(json.dumps({"pack_id": "writing"}), encoding="utf-8")
            self.assertTrue(release_is_ready(root))

    def test_edition_pack_registry_must_match_discovered_packs(self):
        with tempfile.TemporaryDirectory() as temporary:
            root = Path(temporary)
            edition = root / "notebooklm/edition.json"
            pack = root / "notebooklm/packs/reading/pack.json"
            edition.parent.mkdir(parents=True)
            pack.parent.mkdir(parents=True)
            edition.write_text(json.dumps({"packs": ["writing"]}), encoding="utf-8")
            pack.write_text("{}", encoding="utf-8")
            with self.assertRaisesRegex(ReleaseReadinessError, "exactly match"):
                release_is_ready(root)

    def test_release_workflow_gates_environment_on_preflight_output(self):
        workflow = (
            Path(__file__).resolve().parents[1]
            / ".github"
            / "workflows"
            / "notebooklm-release.yml"
        ).read_text(encoding="utf-8")
        self.assertIn("outputs:", workflow)
        self.assertIn("ready: " + "$" + "{{ steps.release-readiness.outputs.ready }}", workflow)
        self.assertIn("needs: preflight", workflow)
        self.assertIn("needs.preflight.outputs.ready == 'true'", workflow)
        self.assertIn("environment:", workflow)


if __name__ == "__main__":
    unittest.main()
