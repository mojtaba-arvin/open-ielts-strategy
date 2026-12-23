import hashlib
import json
import subprocess
import tempfile
import shutil
import unittest
import zipfile
from pathlib import Path

from jsonschema import Draft202012Validator, FormatChecker

from scripts.notebooklm.prepare_release import prepare_release
from scripts.notebooklm.publisher import PublicationError
from scripts.validate_notebooklm_schemas import validate_repository


def write_json(path, value):
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(json.dumps(value), encoding="utf-8")


def git(root, *args):
    return subprocess.run(["git", *args], cwd=root, check=True, capture_output=True, text=True).stdout.strip()


def release_fixture(root, *, include_notes=True):
    pack_dir = root / "notebooklm/packs/writing"
    content = "# Prompt analysis\n\nIdentify the task, constraints, and required response.\n"
    source_path = pack_dir / "sources/wrt-001.md"
    source_path.parent.mkdir(parents=True)
    source_path.write_text(content, encoding="utf-8")
    digest = hashlib.sha256(content.encode("utf-8")).hexdigest()
    edition = {
        "schema_version": 1,
        "edition_id": "notebooklm",
        "version": "0.1.0",
        "release_notes": "Initial reviewed Edition snapshot.",
        "packs": ["writing"],
    }
    pack = {
        "schema_version": 1,
        "edition_id": "notebooklm",
        "pack_id": "writing",
        "version": "0.1.0",
        "title": "Writing",
        "description": "Original writing strategy source.",
        "language": "en",
        "release_notes": "Initial writing learning source.",
        "source_budget": {"max_sources": 40, "max_total_words": 1000},
        "sources": ["metadata/wrt-001.json"],
    }
    if not include_notes:
        pack.pop("release_notes")
    write_json(root / "notebooklm/edition.json", edition)
    write_json(pack_dir / "pack.json", pack)
    write_json(pack_dir / "metadata/wrt-001.json", {
        "schema_version": 1,
        "source_id": "wrt-001",
        "title": "Prompt analysis",
        "path": "sources/wrt-001.md",
        "language": "en",
        "content_origin": "original",
        "rights": {
            "publication_status": "covered_by_project_license",
            "permitted_operations": ["redistribute_source"],
            "rights_holder": "Project author",
            "license_expression": "MIT",
            "evidence_ref": "project-license:MIT",
            "reviewer": "maintainer",
            "reviewed_at": "2026-01-01T00:00:00Z",
            "content_digest": digest,
            "scope": {
                "content_digest": digest,
                "edition_id": "notebooklm",
                "pack_ids": ["writing"],
                "formats": ["markdown", "zip"],
                "territories": ["worldwide"],
                "audiences": ["public"],
                "permitted_operations": ["redistribute_source"],
                "valid_from": "2026-01-01T00:00:00Z",
                "expires_at": "2099-01-01T00:00:00Z",
            },
        },
        "content_review": {"status": "approved", "reviewer": "editor", "reviewed_at": "2026-01-01T00:00:00Z", "content_digest": digest},
        "privacy_review": {"status": "approved", "reviewer": "privacy-reviewer", "reviewed_at": "2026-01-01T00:00:00Z", "content_digest": digest},
        "publication_approval": {"status": "approved", "reviewer": "maintainer", "reviewed_at": "2026-01-01T00:00:00Z", "content_digest": digest},
    })
    git(root, "init")
    git(root, "config", "user.name", "Test Maintainer")
    git(root, "config", "user.email", "test@example.invalid")
    git(root, "add", ".")
    git(root, "commit", "-m", "test(notebooklm): add synthetic release fixture")
    return git(root, "rev-parse", "HEAD")


class NotebookLMReleasePreparationTests(unittest.TestCase):
    def test_prepare_release_builds_pack_and_edition_assets_deterministically(self):
        with tempfile.TemporaryDirectory() as temporary:
            root = Path(temporary) / "repo"
            root.mkdir()
            commit = release_fixture(root)
            shutil.copytree(Path(__file__).resolve().parents[1] / "notebooklm" / "schemas", root / "notebooklm" / "schemas")
            first = prepare_release(root, Path(temporary) / "dist-a", commit)
            second = prepare_release(root, Path(temporary) / "dist-b", commit)
            self.assertEqual(first["edition"]["tag"], "notebooklm-v0.1.0")
            self.assertEqual(first["packs"][0]["tag"], "notebooklm-writing-v0.1.0")
            pack_notes_path = Path(temporary) / "dist-a" / first["packs"][0]["notes"]
            pack_notes = pack_notes_path.read_text(encoding="utf-8")
            self.assertNotIn("- Edition: ", pack_notes)
            self.assertIn(f"- Pack source commit: {commit}", pack_notes)
            first_edition = Path(temporary) / "dist-a" / first["edition"]["archive"]
            second_edition = Path(temporary) / "dist-b" / second["edition"]["archive"]
            self.assertEqual(first_edition.read_bytes(), second_edition.read_bytes())
            first_pack = Path(temporary) / "dist-a" / first["packs"][0]["archive"]
            second_pack = Path(temporary) / "dist-b" / second["packs"][0]["archive"]
            self.assertEqual(first_pack.read_bytes(), second_pack.read_bytes())
            with zipfile.ZipFile(first_edition) as archive:
                self.assertIn("edition-manifest.json", archive.namelist())
                self.assertIn("packs/writing-v0.1.0.zip", archive.namelist())
            manifest_path = Path(temporary) / "dist-a" / first["packs"][0]["manifest"]
            manifest = json.loads(manifest_path.read_text(encoding="utf-8"))
            pack_schema = json.loads((root / "notebooklm/schemas/manifest.schema.json").read_text(encoding="utf-8"))
            Draft202012Validator(pack_schema, format_checker=FormatChecker()).validate(manifest)
            edition_manifest_path = Path(temporary) / "dist-a" / first["edition"]["manifest"]
            edition_manifest = json.loads(edition_manifest_path.read_text(encoding="utf-8"))
            catalog_entry_path = Path(temporary) / "dist-a" / first["packs"][0]["catalog_entry"]
            catalog_entry = json.loads(catalog_entry_path.read_text(encoding="utf-8"))
            catalog_schema = json.loads((root / "notebooklm/schemas/catalog-entry.schema.json").read_text(encoding="utf-8"))
            Draft202012Validator(catalog_schema, format_checker=FormatChecker()).validate(catalog_entry)
            self.assertTrue(catalog_entry["asset_url"].endswith(first["packs"][0]["archive"]))
            edition_schema = json.loads((root / "notebooklm/schemas/edition-manifest.schema.json").read_text(encoding="utf-8"))
            Draft202012Validator(edition_schema, format_checker=FormatChecker()).validate(edition_manifest)
            self.assertEqual(manifest["edition"], {"id": "notebooklm"})
            self.assertNotIn("version", manifest["edition"])
            self.assertTrue((Path(temporary) / "dist-a" / first["packs"][0]["archive_checksum"]).is_file())
            self.assertTrue((Path(temporary) / "dist-a" / first["packs"][0]["release_checksums"]).is_file())
            self.assertTrue((Path(temporary) / "dist-a" / "release-checksums.sha256").is_file())

    def test_missing_pack_release_notes_block_preparation(self):
        with tempfile.TemporaryDirectory() as temporary:
            root = Path(temporary) / "repo"
            root.mkdir()
            commit = release_fixture(root, include_notes=False)
            with self.assertRaisesRegex(PublicationError, "pack release_notes"):
                prepare_release(root, Path(temporary) / "dist", commit)


    def test_repository_validator_checks_schema_rights_and_build(self):
        with tempfile.TemporaryDirectory() as temporary:
            root = Path(temporary) / "repo"
            root.mkdir()
            release_fixture(root)
            shutil.copytree(Path(__file__).resolve().parents[1] / "notebooklm" / "schemas", root / "notebooklm" / "schemas")
            self.assertEqual(validate_repository(root), [])


if __name__ == "__main__":
    unittest.main()
