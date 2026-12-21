import json
import tempfile
import unittest
from pathlib import Path
from types import SimpleNamespace
from unittest.mock import patch

from scripts.notebooklm.publish_releases import (
    ReleaseError,
    asset_path,
    existing_asset_matches,
    remote_tag_exists,
)


class NotebookLMReleasePublisherTests(unittest.TestCase):
    def test_remote_tag_absence_is_distinct_from_git_error(self):
        with tempfile.TemporaryDirectory() as temporary:
            with patch("scripts.notebooklm.publish_releases.run", return_value=SimpleNamespace(returncode=2, stdout="", stderr="")):
                self.assertFalse(remote_tag_exists("notebooklm-writing-v1.0.0", Path(temporary)))
            with patch("scripts.notebooklm.publish_releases.run", return_value=SimpleNamespace(returncode=0, stdout="abc\trefs/tags/notebooklm-writing-v1.0.0\n", stderr="")):
                self.assertTrue(remote_tag_exists("notebooklm-writing-v1.0.0", Path(temporary)))

    def test_release_asset_path_rejects_traversal(self):
        with tempfile.TemporaryDirectory() as temporary:
            root = Path(temporary)
            with self.assertRaisesRegex(ReleaseError, "unsafe release asset path"):
                asset_path(root, "../secret.txt")

    def test_existing_edition_manifest_ignores_only_source_commit(self):
        with tempfile.TemporaryDirectory() as temporary:
            root = Path(temporary)
            current = root / "edition-manifest.json"
            current.write_text(json.dumps({"source_commit": "b" * 40, "packs": [{"id": "writing", "version": "1.0.0"}]}), encoding="utf-8")
            preflight = root / "preflight"
            preflight.mkdir()

            def fake_run(command, check=False):
                destination = Path(command[command.index("--dir") + 1])
                (destination / "edition-manifest.json").write_text(
                    json.dumps({"source_commit": "a" * 40, "packs": [{"id": "writing", "version": "1.0.0"}]}),
                    encoding="utf-8",
                )
                return SimpleNamespace(returncode=0, stdout="", stderr="")

            with patch("scripts.notebooklm.publish_releases.run", side_effect=fake_run):
                self.assertTrue(existing_asset_matches("notebooklm-v1.0.0", "edition-manifest.json", current, preflight))

    def test_existing_pack_manifest_requires_exact_match(self):
        with tempfile.TemporaryDirectory() as temporary:
            root = Path(temporary)
            current = root / "manifest.json"
            current.write_text('{"source_commit":"b"}', encoding="utf-8")
            preflight = root / "preflight"
            preflight.mkdir()

            def fake_run(command, check=False):
                destination = Path(command[command.index("--dir") + 1])
                (destination / "manifest.json").write_text('{"source_commit":"a"}', encoding="utf-8")
                return SimpleNamespace(returncode=0, stdout="", stderr="")

            with patch("scripts.notebooklm.publish_releases.run", side_effect=fake_run):
                self.assertFalse(existing_asset_matches("notebooklm-writing-v1.0.0", "manifest.json", current, preflight))


if __name__ == "__main__":
    unittest.main()
