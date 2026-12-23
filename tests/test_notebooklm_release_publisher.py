import hashlib
import json
import tempfile
import unittest
import zipfile
from pathlib import Path
from types import SimpleNamespace
from unittest.mock import patch

from scripts.notebooklm.publish_releases import (
    ReleaseError,
    asset_path,
    existing_asset_matches,
    existing_edition_archive_matches,
    existing_release_metadata_matches,
    normalize_release_notes,
    publish_release,
    remote_tag_exists,
    verify_checksum_file,
)


def legacy_release_api_fields(tag):
    inventory_path = (
        Path(__file__).resolve().parents[1]
        / "scripts"
        / "notebooklm"
        / "legacy-mutable-releases.json"
    )
    inventory = json.loads(inventory_path.read_text(encoding="utf-8"))
    record = next(item for item in inventory["releases"] if item["tag_name"] == tag)
    return {
        "id": record["release_id"],
        "published_at": record["published_at"],
        "immutable": record["immutable"],
        "assets": record["assets"],
    }


class NotebookLMReleasePublisherTests(unittest.TestCase):
    def test_remote_tag_absence_is_distinct_from_git_error(self):
        with tempfile.TemporaryDirectory() as temporary:
            with patch(
                "scripts.notebooklm.publish_releases.run",
                return_value=SimpleNamespace(returncode=2, stdout="", stderr=""),
            ):
                self.assertFalse(
                    remote_tag_exists("notebooklm-writing-v1.0.0", Path(temporary))
                )
            with patch(
                "scripts.notebooklm.publish_releases.run",
                return_value=SimpleNamespace(
                    returncode=0,
                    stdout="abc\trefs/tags/notebooklm-writing-v1.0.0\n",
                    stderr="",
                ),
            ):
                self.assertTrue(
                    remote_tag_exists("notebooklm-writing-v1.0.0", Path(temporary))
                )

    def test_release_asset_path_rejects_traversal(self):
        with tempfile.TemporaryDirectory() as temporary:
            root = Path(temporary)
            with self.assertRaisesRegex(ReleaseError, "unsafe release asset path"):
                asset_path(root, "../secret.txt")

    def test_existing_edition_manifest_ignores_only_source_commit(self):
        with tempfile.TemporaryDirectory() as temporary:
            root = Path(temporary)
            current = root / "edition-manifest.json"
            current.write_text(
                json.dumps(
                    {"source_commit": "b" * 40, "packs": [{"id": "writing", "version": "1.0.0"}]}
                ),
                encoding="utf-8",
            )
            preflight = root / "preflight"
            preflight.mkdir()

            def fake_run(command, check=False):
                destination = Path(command[command.index("--dir") + 1])
                (destination / "edition-manifest.json").write_text(
                    json.dumps(
                        {
                            "source_commit": "a" * 40,
                            "packs": [{"id": "writing", "version": "1.0.0"}],
                        }
                    ),
                    encoding="utf-8",
                )
                return SimpleNamespace(returncode=0, stdout="", stderr="")

            with patch("scripts.notebooklm.publish_releases.run", side_effect=fake_run):
                self.assertTrue(
                    existing_asset_matches(
                        "notebooklm-v1.0.0", "edition-manifest.json", current, preflight
                    )
                )

    def test_existing_pack_manifest_requires_exact_match(self):
        with tempfile.TemporaryDirectory() as temporary:
            root = Path(temporary)
            current = root / "manifest.json"
            current.write_text('{"source_commit":"b"}', encoding="utf-8")
            preflight = root / "preflight"
            preflight.mkdir()

            def fake_run(command, check=False):
                destination = Path(command[command.index("--dir") + 1])
                (destination / "manifest.json").write_text(
                    '{"source_commit":"a"}', encoding="utf-8"
                )
                return SimpleNamespace(returncode=0, stdout="", stderr="")

            with patch("scripts.notebooklm.publish_releases.run", side_effect=fake_run):
                self.assertFalse(
                    existing_asset_matches(
                        "notebooklm-writing-v1.0.0", "manifest.json", current, preflight
                    )
                )


    def test_existing_release_can_verify_multiple_assets_under_one_tag(self):
        with tempfile.TemporaryDirectory() as temporary:
            root = Path(temporary)
            preflight = root / "preflight"
            current_manifest = root / "manifest.json"
            current_catalog = root / "catalog-entry.json"
            current_manifest.write_text('{"version":"1.0.0"}', encoding="utf-8")
            current_catalog.write_text('{"id":"writing"}', encoding="utf-8")

            def fake_run(command, check=False):
                asset_name = command[command.index("--pattern") + 1]
                destination = Path(command[command.index("--dir") + 1])
                source = root / asset_name
                (destination / asset_name).write_bytes(source.read_bytes())
                return SimpleNamespace(returncode=0, stdout="", stderr="")

            with patch("scripts.notebooklm.publish_releases.run", side_effect=fake_run):
                self.assertTrue(
                    existing_asset_matches(
                        "notebooklm-writing-v1.0.0",
                        "manifest.json",
                        current_manifest,
                        preflight,
                    )
                )
                self.assertTrue(
                    existing_asset_matches(
                        "notebooklm-writing-v1.0.0",
                        "catalog-entry.json",
                        current_catalog,
                        preflight,
                    )
                )

    def test_existing_edition_archive_ignores_only_top_level_source_commit(self):
        with tempfile.TemporaryDirectory() as temporary:
            root = Path(temporary)
            current = root / "edition.zip"
            preflight = root / "preflight"

            def write_archive(path, source_commit, pack_content):
                with zipfile.ZipFile(path, "w", compression=zipfile.ZIP_DEFLATED) as archive:
                    archive.writestr(
                        "edition-manifest.json",
                        json.dumps(
                            {
                                "source_commit": source_commit,
                                "packs": [{"id": "writing", "version": "1.0.0"}],
                            },
                            sort_keys=True,
                        ),
                    )
                    archive.writestr("packs/writing.zip", pack_content)

            write_archive(current, "b" * 40, b"immutable pack bytes")

            def fake_run(command, check=False):
                destination = Path(command[command.index("--dir") + 1])
                write_archive(
                    destination / "edition.zip",
                    "a" * 40,
                    b"immutable pack bytes",
                )
                return SimpleNamespace(returncode=0, stdout="", stderr="")

            with patch("scripts.notebooklm.publish_releases.run", side_effect=fake_run):
                self.assertTrue(
                    existing_edition_archive_matches(
                        "notebooklm-v1.0.0",
                        "edition.zip",
                        current,
                        preflight,
                    )
                )

    def test_edition_checksum_file_must_cover_and_match_all_assets(self):
        with tempfile.TemporaryDirectory() as temporary:
            root = Path(temporary)
            manifest = root / "edition-manifest.json"
            archive = root / "edition.zip"
            checksums = root / "release-checksums.sha256"
            manifest.write_bytes(b'{"packs":[]}')
            archive.write_bytes(b"archive")
            checksums.write_text(
                f"{hashlib.sha256(manifest.read_bytes()).hexdigest()}  {manifest.name}\n"
                f"{hashlib.sha256(archive.read_bytes()).hexdigest()}  {archive.name}\n",
                encoding="utf-8",
            )
            verify_checksum_file(checksums, [manifest, archive])
            archive.write_bytes(b"tampered")
            with self.assertRaisesRegex(ReleaseError, "checksum mismatch"):
                verify_checksum_file(checksums, [manifest, archive])

    @patch.dict("os.environ", {"GITHUB_REPOSITORY": "mojtaba-arvin/open-ielts-strategy"})
    def test_new_release_verification_rejects_missing_uploaded_assets(self):
        with tempfile.TemporaryDirectory() as temporary:
            root = Path(temporary)
            notes = root / "notes.md"
            archive = root / "pack.zip"
            checksum = root / "pack.sha256"
            notes.write_text("Release notes", encoding="utf-8")
            archive.write_bytes(b"pack")
            checksum.write_text("digest", encoding="utf-8")

            def fake_run(command, cwd=None, check=True):
                if command[1:3] == ["release", "create"]:
                    return SimpleNamespace(returncode=0, stdout="", stderr="")
                return SimpleNamespace(
                    returncode=0,
                    stdout=json.dumps(
                        {
                            "tag_name": "notebooklm-writing-v1.0.0",
                            "name": "writing v1.0.0",
                            "body": "Release notes",
                            "assets": [{"name": "pack.zip"}],
                        }
                    ),
                    stderr="",
                )

            with patch("scripts.notebooklm.publish_releases.run", side_effect=fake_run):
                with self.assertRaisesRegex(ReleaseError, "missing assets"):
                    publish_release(
                        "notebooklm-writing-v1.0.0",
                        "writing v1.0.0",
                        "main",
                        notes,
                        [archive, checksum],
                        root,
                    )

    @patch.dict("os.environ", {"GITHUB_REPOSITORY": "mojtaba-arvin/open-ielts-strategy"})
    def test_new_release_verification_rejects_unexpected_uploaded_assets(self):
        with tempfile.TemporaryDirectory() as temporary:
            root = Path(temporary)
            notes = root / "notes.md"
            archive = root / "pack.zip"
            checksum = root / "pack.sha256"
            notes.write_text("Release notes", encoding="utf-8")
            archive.write_bytes(b"pack")
            checksum.write_text("digest", encoding="utf-8")

            def fake_run(command, cwd=None, check=True):
                if command[1:3] == ["release", "create"]:
                    return SimpleNamespace(returncode=0, stdout="", stderr="")
                return SimpleNamespace(
                    returncode=0,
                    stdout=json.dumps({
                        "tag_name": "notebooklm-writing-v1.0.0",
                        "name": "writing v1.0.0",
                        "body": "Release notes",
                        "immutable": True,
                        "assets": [
                            {"name": "pack.zip"},
                            {"name": "pack.sha256"},
                            {"name": "unexpected.txt"},
                        ],
                    }),
                    stderr="",
                )

            with patch("scripts.notebooklm.publish_releases.run", side_effect=fake_run):
                with self.assertRaisesRegex(ReleaseError, "unexpected assets"):
                    publish_release(
                        "notebooklm-writing-v1.0.0",
                        "writing v1.0.0",
                        "main",
                        notes,
                        [archive, checksum],
                        root,
                    )

    @patch.dict("os.environ", {"GITHUB_REPOSITORY": "mojtaba-arvin/open-ielts-strategy"})
    def test_new_release_verification_rejects_duplicate_uploaded_asset_names(self):
        with tempfile.TemporaryDirectory() as temporary:
            root = Path(temporary)
            notes = root / "notes.md"
            archive = root / "pack.zip"
            checksum = root / "pack.sha256"
            notes.write_text("Release notes", encoding="utf-8")
            archive.write_bytes(b"pack")
            checksum.write_text("digest", encoding="utf-8")

            def fake_run(command, cwd=None, check=True):
                if command[1:3] == ["release", "create"]:
                    return SimpleNamespace(returncode=0, stdout="", stderr="")
                return SimpleNamespace(
                    returncode=0,
                    stdout=json.dumps({
                        "tag_name": "notebooklm-writing-v1.0.0",
                        "name": "writing v1.0.0",
                        "body": "Release notes",
                        "immutable": True,
                        "assets": [
                            {"name": "pack.zip"},
                            {"name": "pack.zip"},
                            {"name": "pack.sha256"},
                        ],
                    }),
                    stderr="",
                )

            with patch("scripts.notebooklm.publish_releases.run", side_effect=fake_run):
                with self.assertRaisesRegex(ReleaseError, "duplicate release asset names"):
                    publish_release(
                        "notebooklm-writing-v1.0.0",
                        "writing v1.0.0",
                        "main",
                        notes,
                        [archive, checksum],
                        root,
                    )

    @patch.dict("os.environ", {"GITHUB_REPOSITORY": "mojtaba-arvin/open-ielts-strategy"})
    def test_new_release_verification_accepts_exact_rest_metadata(self):
        with tempfile.TemporaryDirectory() as temporary:
            root = Path(temporary)
            notes = root / "notes.md"
            archive = root / "pack.zip"
            checksum = root / "pack.sha256"
            notes.write_text("Release notes", encoding="utf-8")
            archive.write_bytes(b"pack")
            checksum.write_text("digest", encoding="utf-8")

            def fake_run(command, cwd=None, check=True):
                if command[1:3] == ["release", "create"]:
                    return SimpleNamespace(returncode=0, stdout="", stderr="")
                return SimpleNamespace(
                    returncode=0,
                    stdout=json.dumps({
                        "tag_name": "notebooklm-writing-v1.0.0",
                        "name": "writing v1.0.0",
                        "body": "Release notes",
                        "draft": False,
                        "immutable": True,
                        "assets": [{"name": "pack.zip"}, {"name": "pack.sha256"}],
                    }),
                    stderr="",
                )

            with patch("scripts.notebooklm.publish_releases.run", side_effect=fake_run):
                publish_release(
                    "notebooklm-writing-v1.0.0",
                    "writing v1.0.0",
                    "main",
                    notes,
                    [archive, checksum],
                    root,
                )

    @patch.dict("os.environ", {"GITHUB_REPOSITORY": "mojtaba-arvin/open-ielts-strategy"})
    def test_new_release_verification_rejects_unpublished_draft(self):
        with tempfile.TemporaryDirectory() as temporary:
            root = Path(temporary)
            notes = root / "notes.md"
            archive = root / "pack.zip"
            checksum = root / "pack.sha256"
            notes.write_text("Release notes", encoding="utf-8")
            archive.write_bytes(b"pack")
            checksum.write_text("digest", encoding="utf-8")

            def fake_run(command, cwd=None, check=True):
                if command[1:3] == ["release", "create"]:
                    return SimpleNamespace(returncode=0, stdout="", stderr="")
                return SimpleNamespace(
                    returncode=0,
                    stdout=json.dumps({
                        "tag_name": "notebooklm-writing-v1.0.0",
                        "name": "writing v1.0.0",
                        "body": "Release notes",
                        "draft": True,
                        "immutable": False,
                        "assets": [{"name": "pack.zip"}, {"name": "pack.sha256"}],
                    }),
                    stderr="",
                )

            with patch("scripts.notebooklm.publish_releases.run", side_effect=fake_run):
                with self.assertRaisesRegex(ReleaseError, "remains a draft"):
                    publish_release(
                        "notebooklm-writing-v1.0.0",
                        "writing v1.0.0",
                        "main",
                        notes,
                        [archive, checksum],
                        root,
                    )

    @patch.dict("os.environ", {"GITHUB_REPOSITORY": "mojtaba-arvin/open-ielts-strategy"})
    def test_new_release_verification_rejects_mutable_release(self):
        with tempfile.TemporaryDirectory() as temporary:
            root = Path(temporary)
            notes = root / "notes.md"
            archive = root / "pack.zip"
            checksum = root / "pack.sha256"
            notes.write_text("Release notes", encoding="utf-8")
            archive.write_bytes(b"pack")
            checksum.write_text("digest", encoding="utf-8")

            def fake_run(command, cwd=None, check=True):
                if command[1:3] == ["release", "create"]:
                    return SimpleNamespace(returncode=0, stdout="", stderr="")
                return SimpleNamespace(
                    returncode=0,
                    stdout=json.dumps({
                        "tag_name": "notebooklm-writing-v1.0.0",
                        "name": "writing v1.0.0",
                        "body": "Release notes",
                        "draft": False,
                        "immutable": False,
                        "assets": [{"name": "pack.zip"}, {"name": "pack.sha256"}],
                    }),
                    stderr="",
                )

            with patch("scripts.notebooklm.publish_releases.run", side_effect=fake_run):
                with self.assertRaisesRegex(ReleaseError, "published .* as mutable"):
                    publish_release(
                        "notebooklm-writing-v1.0.0",
                        "writing v1.0.0",
                        "main",
                        notes,
                        [archive, checksum],
                        root,
                    )

    @patch.dict("os.environ", {"GITHUB_REPOSITORY": "mojtaba-arvin/open-ielts-strategy"})
    def test_existing_edition_release_ignores_only_source_commit_line(self):
        with tempfile.TemporaryDirectory() as temporary:
            root = Path(temporary)
            notes = root / "notes.md"
            notes.write_text(
                "# Edition release\n\n- Source commit: " + "a" * 40 + "\n\nRelease notes\n",
                encoding="utf-8",
            )
            response = SimpleNamespace(
                returncode=0,
                stdout=json.dumps({
                    "tag_name": "notebooklm-v0.1.0",
                    "name": "notebooklm learning edition v0.1.0",
                    "body": "# Edition release\n\n- Source commit: " + "b" * 40 + "\n\nRelease notes\n",
                    **legacy_release_api_fields("notebooklm-v0.1.0"),
                }),
                stderr="",
            )
            with patch("scripts.notebooklm.publish_releases.run", return_value=response):
                self.assertTrue(
                    existing_release_metadata_matches(
                        "notebooklm-v0.1.0",
                        "notebooklm learning edition v0.1.0",
                        notes,
                        root,
                    )
                )

    def test_release_notes_normalize_only_edition_source_commit(self):
        old = (
            "# Edition release\n\n"
            "- Source commit: " + "a" * 40 + "\n"
            "- Pack source commit: " + "b" * 40 + "\n\n"
            "Edition notes stay strict.\n"
        )
        new = (
            "# Edition release\n\n"
            "- Source commit: " + "c" * 40 + "\n"
            "- Pack source commit: " + "b" * 40 + "\n\n"
            "Edition notes stay strict.\n"
        )
        changed_pack_commit = new.replace("Pack source commit: " + "b" * 40, "Pack source commit: " + "d" * 40)
        changed_notes = new.replace("Edition notes stay strict.", "Changed Edition notes.")
        self.assertEqual(normalize_release_notes(old), normalize_release_notes(new))
        self.assertNotEqual(normalize_release_notes(old), normalize_release_notes(changed_pack_commit))
        self.assertNotEqual(normalize_release_notes(old), normalize_release_notes(changed_notes))

    def test_edition_release_normalizes_only_known_historical_wording(self):
        legacy = (
            "# Edition release\n\n"
            "This is an immutable snapshot of the listed Pack versions. Individual Packs are also released independently. "
            "See edition-manifest.json and release-checksums.sha256 for inventory and integrity. "
            "NotebookLM compatibility is asserted only for Pack versions with a passing manual acceptance report.\n"
        )
        current = (
            "# Edition release\n\n"
            "This is a versioned snapshot of the listed Pack versions. Individual Packs are also released independently. "
            "See edition-manifest.json and release-checksums.sha256 for inventory and integrity. "
            "The repository-level immutable-release setting is enabled; verify that every newly published GitHub Release reports immutable=true. "
            "NotebookLM compatibility is asserted only for Pack versions with a passing manual acceptance report.\n"
        )
        changed = current.replace("reports immutable=true", "reports immutable=false")
        self.assertEqual(normalize_release_notes(legacy), normalize_release_notes(current))
        self.assertNotEqual(normalize_release_notes(legacy), normalize_release_notes(changed))
        self.assertNotEqual(
            normalize_release_notes(legacy, pack_release=True),
            normalize_release_notes(current, pack_release=True),
        )

    def test_pack_release_normalization_removes_only_legacy_edition_context(self):
        legacy = (
            "# Pack release\n\n"
            "- Edition: notebooklm v0.1.1\n"
            "- Pack: writing-task-2-foundations v0.1.1\n"
            "- Pack source commit: " + "a" * 40 + "\n\n"
            "Pack notes stay strict.\n"
        )
        current = (
            "# Pack release\n\n"
            "- Pack: writing-task-2-foundations v0.1.1\n"
            "- Pack source commit: " + "a" * 40 + "\n\n"
            "Pack notes stay strict.\n"
        )
        changed_pack_commit = current.replace("Pack source commit: " + "a" * 40, "Pack source commit: " + "b" * 40)
        changed_notes = current.replace("Pack notes stay strict.", "Changed Pack notes.")
        self.assertEqual(
            normalize_release_notes(legacy, pack_release=True),
            normalize_release_notes(current, pack_release=True),
        )
        self.assertNotEqual(
            normalize_release_notes(legacy, pack_release=True),
            normalize_release_notes(changed_pack_commit, pack_release=True),
        )
        self.assertNotEqual(
            normalize_release_notes(legacy, pack_release=True),
            normalize_release_notes(changed_notes, pack_release=True),
        )

    @patch.dict("os.environ", {"GITHUB_REPOSITORY": "mojtaba-arvin/open-ielts-strategy"})
    def test_existing_pack_release_ignores_only_legacy_edition_context_line(self):
        with tempfile.TemporaryDirectory() as temporary:
            root = Path(temporary)
            pack_commit = "a" * 40
            notes = root / "notes.md"
            notes.write_text(
                "# Pack release\n\n- Pack: writing-task-2-foundations v0.1.1\n"
                + "- Pack source commit: " + pack_commit
                + "\n\nRelease notes stay strict.\n",
                encoding="utf-8",
            )
            response_body = (
                "# Pack release\n\n- Edition: notebooklm v0.1.1\n"
                "- Pack: writing-task-2-foundations v0.1.1\n"
                + "- Pack source commit: " + pack_commit
                + "\n\nRelease notes stay strict.\n"
            )
            response = SimpleNamespace(
                returncode=0,
                stdout=json.dumps({
                    "tag_name": "notebooklm-writing-task-2-foundations-v0.1.1",
                    "name": "notebooklm: writing-task-2-foundations v0.1.1",
                    "body": response_body,
                    **legacy_release_api_fields("notebooklm-writing-task-2-foundations-v0.1.1"),
                }),
                stderr="",
            )
            with patch("scripts.notebooklm.publish_releases.run", return_value=response):
                self.assertTrue(
                    existing_release_metadata_matches(
                        "notebooklm-writing-task-2-foundations-v0.1.1",
                        "notebooklm: writing-task-2-foundations v0.1.1",
                        notes,
                        root,
                        pack_release=True,
                    )
                )

            response.stdout = json.dumps({
                "tag_name": "notebooklm-writing-task-2-foundations-v0.1.1",
                "name": "notebooklm: writing-task-2-foundations v0.1.1",
                "body": response_body.replace(
                    "Release notes stay strict.", "A different release note."
                ),
                **legacy_release_api_fields("notebooklm-writing-task-2-foundations-v0.1.1"),
            })
            with patch("scripts.notebooklm.publish_releases.run", return_value=response):
                self.assertFalse(
                    existing_release_metadata_matches(
                        "notebooklm-writing-task-2-foundations-v0.1.1",
                        "notebooklm: writing-task-2-foundations v0.1.1",
                        notes,
                        root,
                        pack_release=True,
                    )
                )

            response.stdout = json.dumps({
                "tag_name": "notebooklm-writing-task-2-foundations-v0.1.1",
                "name": "notebooklm: writing-task-2-foundations v0.1.1",
                "body": response_body.replace(
                    pack_commit, "b" * 40
                ),
                **legacy_release_api_fields("notebooklm-writing-task-2-foundations-v0.1.1"),
            })
            with patch("scripts.notebooklm.publish_releases.run", return_value=response):
                self.assertFalse(
                    existing_release_metadata_matches(
                        "notebooklm-writing-task-2-foundations-v0.1.1",
                        "notebooklm: writing-task-2-foundations v0.1.1",
                        notes,
                        root,
                        pack_release=True,
                    )
                )

    @patch.dict("os.environ", {"GITHUB_REPOSITORY": "mojtaba-arvin/open-ielts-strategy"})
    def test_existing_mutable_release_not_in_legacy_inventory_is_rejected(self):
        with tempfile.TemporaryDirectory() as temporary:
            root = Path(temporary)
            notes = root / "notes.md"
            notes.write_text("Expected release notes", encoding="utf-8")
            response = SimpleNamespace(
                returncode=0,
                stdout=json.dumps({
                    "id": 999999,
                    "tag_name": "notebooklm-writing-v1.0.0",
                    "name": "writing v1.0.0",
                    "body": "Expected release notes",
                    "published_at": "2026-12-23T00:00:00Z",
                    "immutable": False,
                    "assets": [],
                }),
                stderr="",
            )
            with patch("scripts.notebooklm.publish_releases.run", return_value=response):
                self.assertFalse(
                    existing_release_metadata_matches(
                        "notebooklm-writing-v1.0.0",
                        "writing v1.0.0",
                        notes,
                        root,
                    )
                )

    @patch.dict("os.environ", {"GITHUB_REPOSITORY": "mojtaba-arvin/open-ielts-strategy"})
    def test_legacy_mutable_release_asset_digest_mismatch_is_rejected(self):
        with tempfile.TemporaryDirectory() as temporary:
            root = Path(temporary)
            notes = root / "notes.md"
            notes.write_text("Legacy release notes", encoding="utf-8")
            metadata = {
                "tag_name": "notebooklm-v0.1.0",
                "name": "notebooklm learning edition v0.1.0",
                "body": "Legacy release notes",
                **legacy_release_api_fields("notebooklm-v0.1.0"),
            }
            metadata["assets"][0]["digest"] = "sha256:" + "0" * 64
            response = SimpleNamespace(
                returncode=0,
                stdout=json.dumps(metadata),
                stderr="",
            )
            with patch("scripts.notebooklm.publish_releases.run", return_value=response):
                self.assertFalse(
                    existing_release_metadata_matches(
                        "notebooklm-v0.1.0",
                        "notebooklm learning edition v0.1.0",
                        notes,
                        root,
                    )
                )

    @patch.dict("os.environ", {"GITHUB_REPOSITORY": "mojtaba-arvin/open-ielts-strategy"})
    def test_existing_immutable_release_is_accepted_without_legacy_allowlist(self):
        with tempfile.TemporaryDirectory() as temporary:
            root = Path(temporary)
            notes = root / "notes.md"
            notes.write_text("New immutable release notes", encoding="utf-8")
            response = SimpleNamespace(
                returncode=0,
                stdout=json.dumps({
                    "id": 999998,
                    "tag_name": "notebooklm-writing-v1.0.0",
                    "name": "writing v1.0.0",
                    "body": "New immutable release notes",
                    "published_at": "2026-12-23T00:00:00Z",
                    "immutable": True,
                    "assets": [],
                }),
                stderr="",
            )
            with patch("scripts.notebooklm.publish_releases.run", return_value=response):
                self.assertTrue(
                    existing_release_metadata_matches(
                        "notebooklm-writing-v1.0.0",
                        "writing v1.0.0",
                        notes,
                        root,
                    )
                )

    @patch.dict("os.environ", {"GITHUB_REPOSITORY": "mojtaba-arvin/open-ielts-strategy"})
    def test_existing_release_metadata_mismatch_is_not_treated_as_identical(self):
        with tempfile.TemporaryDirectory() as temporary:
            root = Path(temporary)
            notes = root / "notes.md"
            notes.write_text("Expected release notes", encoding="utf-8")
            response = SimpleNamespace(
                returncode=0,
                stdout=json.dumps(
                    {
                        "tagName": "notebooklm-writing-v1.0.0",
                        "name": "unexpected title",
                        "body": "Expected release notes",
                    }
                ),
                stderr="",
            )
            with patch(
                "scripts.notebooklm.publish_releases.run",
                return_value=response,
            ):
                from scripts.notebooklm.publish_releases import (
                    existing_release_metadata_matches,
                )

                self.assertFalse(
                    existing_release_metadata_matches(
                        "notebooklm-writing-v1.0.0",
                        "writing v1.0.0",
                        notes,
                        root,
                    )
                )


if __name__ == "__main__":
    unittest.main()
