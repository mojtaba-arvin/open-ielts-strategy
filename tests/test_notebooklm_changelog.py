import hashlib
import json
import tempfile
import unittest
from pathlib import Path
from types import SimpleNamespace
from unittest.mock import patch

from scripts.notebooklm.enrich_release_notes import ChangelogError, download_manifest, enrich_plan, previous_pack_tag, source_changes


class NotebookLMChangelogTests(unittest.TestCase):
    def test_source_changes_classify_added_changed_and_removed_ids(self):
        current = {"sources": [
            {"source_id": "WRT-001", "sha256": "a"},
            {"source_id": "WRT-002", "sha256": "c"},
            {"source_id": "WRT-004", "sha256": "d"},
            {"source_id": "WRT-005", "sha256": "same", "title": "Updated title"},
        ]}
        previous = {"sources": [
            {"source_id": "WRT-001", "sha256": "a"},
            {"source_id": "WRT-002", "sha256": "b"},
            {"source_id": "WRT-003", "sha256": "x"},
            {"source_id": "WRT-005", "sha256": "same", "title": "Previous title"},
        ]}
        self.assertEqual(source_changes(current, previous), {
            "added": ["WRT-004"],
            "changed": ["WRT-002", "WRT-005"],
            "removed": ["WRT-003"],
        })

    def test_previous_tag_selects_highest_lower_stable_pack_version(self):
        releases = [
            {"tagName": "notebooklm-writing-v1.0.0"},
            {"tagName": "notebooklm-writing-v1.4.0"},
            {"tagName": "notebooklm-writing-v2.0.0", "isPrerelease": True},
            {"tagName": "notebooklm-reading-v1.9.0"},
            {"tagName": "notebooklm-v1.9.0"},
        ]
        self.assertEqual(previous_pack_tag("writing", "2.0.0", releases), "notebooklm-writing-v1.4.0")
        self.assertIsNone(previous_pack_tag("writing", "1.0.0", releases))

    def test_enrich_plan_adds_source_changes_and_edition_pack_inventory(self):
        with tempfile.TemporaryDirectory() as temporary:
            output = Path(temporary)
            (output / "writing-v1.1.0").mkdir()
            (output / "writing-v1.1.0" / "manifest.json").write_text(json.dumps({
                "sources": [
                    {"source_id": "WRT-001", "sha256": "new"},
                    {"source_id": "WRT-003", "sha256": "third"},
                ]
            }), encoding="utf-8")
            (output / "writing-notes.md").write_text("# Writing v1.1.0\n", encoding="utf-8")
            (output / "edition-notes.md").write_text("# Edition v1.1.0\n", encoding="utf-8")
            plan = {
                "schema_version": 1,
                "edition": {"notes": "edition-notes.md"},
                "packs": [{
                    "id": "writing",
                    "version": "1.1.0",
                    "tag": "notebooklm-writing-v1.1.0",
                    "manifest": "writing-v1.1.0/manifest.json",
                    "notes": "writing-notes.md",
                }],
            }
            plan_path = output / "release-plan.json"
            plan_path.write_text(json.dumps(plan), encoding="utf-8")
            releases = [{"tagName": "notebooklm-writing-v1.0.0"}]

            def downloader(tag, temporary_root):
                return {"pack": {"id": "writing", "version": "1.0.0"}, "sources": [
                    {"source_id": "WRT-001", "sha256": "old"},
                    {"source_id": "WRT-002", "sha256": "removed"},
                ]}

            result = enrich_plan(plan_path, output, releases, downloader)
            self.assertEqual(result[0]["added"], ["WRT-003"])
            self.assertEqual(result[0]["changed"], ["WRT-001"])
            self.assertEqual(result[0]["removed"], ["WRT-002"])
            notes = (output / "writing-notes.md").read_text(encoding="utf-8")
            self.assertIn("Added source IDs: WRT-003", notes)
            self.assertIn("Changed source IDs: WRT-001", notes)
            self.assertIn("Removed source IDs: WRT-002", notes)
            edition_notes = (output / "edition-notes.md").read_text(encoding="utf-8")
            self.assertIn("writing: 1.1.0", edition_notes)


    def test_previous_manifest_checksum_is_verified(self):
        with tempfile.TemporaryDirectory() as temporary:
            root = Path(temporary)
            manifest_bytes = json.dumps({"sources": []}).encode("utf-8")
            digest = hashlib.sha256(manifest_bytes).hexdigest()

            def fake_run(command, **kwargs):
                destination = Path(command[command.index("--dir") + 1])
                (destination / "manifest.json").write_bytes(manifest_bytes)
                (destination / "checksums.sha256").write_text(f"{digest}  manifest.json\n", encoding="utf-8")
                return SimpleNamespace(returncode=0, stdout="", stderr="")

            with patch("scripts.notebooklm.enrich_release_notes.subprocess.run", side_effect=fake_run):
                self.assertEqual(download_manifest("notebooklm-writing-v1.0.0", root), {"sources": []})

    def test_previous_manifest_checksum_mismatch_blocks_changelog(self):
        with tempfile.TemporaryDirectory() as temporary:
            root = Path(temporary)
            manifest_bytes = json.dumps({"sources": []}).encode("utf-8")

            def fake_run(command, **kwargs):
                destination = Path(command[command.index("--dir") + 1])
                (destination / "manifest.json").write_bytes(manifest_bytes)
                (destination / "checksums.sha256").write_text(f"{'0' * 64}  manifest.json\n", encoding="utf-8")
                return SimpleNamespace(returncode=0, stdout="", stderr="")

            with patch("scripts.notebooklm.enrich_release_notes.subprocess.run", side_effect=fake_run):
                with self.assertRaisesRegex(ChangelogError, "checksum is missing or invalid"):
                    download_manifest("notebooklm-writing-v1.0.0", root)


if __name__ == "__main__":
    unittest.main()
