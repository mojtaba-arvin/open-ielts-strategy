import hashlib
import json
import stat
import tempfile
import unittest
import zipfile
from io import BytesIO
from pathlib import Path

from scripts.build_notebooklm_import_pages import ImportPageError, render_import_page


def archive_bytes(source_text="# Start Here\n\nLearn the key strategy.\n", digest_override=None, archive_name="sources/wrt-001.md", extra_entries=None, symlink=False, source_id="wrt-001", second_source_id=None):
    raw = source_text.encode("utf-8")
    sources = [{
        "source_id": source_id,
        "title": "Start Here",
        "path": "sources/wrt-001.md",
        "sha256": digest_override or hashlib.sha256(raw).hexdigest(),
    }]
    second_raw = b"# Second Source\n\nSecond source content.\n"
    if second_source_id is not None:
        sources.append({
            "source_id": second_source_id,
            "title": "Second Source",
            "path": "sources/wrt-002.md",
            "sha256": hashlib.sha256(second_raw).hexdigest(),
        })
    manifest = {
        "format": "notebooklm-learning-pack",
        "pack": {"id": "writing-task-2", "version": "0.1.0", "title": "Writing Task 2"},
        "sources": sources,
    }
    output = BytesIO()
    with zipfile.ZipFile(output, "w", zipfile.ZIP_DEFLATED) as archive:
        archive.writestr("manifest.json", json.dumps(manifest))
        archive.writestr(archive_name, raw)
        if second_source_id is not None:
            archive.writestr("sources/wrt-002.md", second_raw)
        archive.writestr("checksums.sha256", "fixture checksum file\n")
        for name, content in (extra_entries or []):
            archive.writestr(name, content)
        if symlink:
            link = zipfile.ZipInfo("sources/link.md")
            link.create_system = 3
            link.external_attr = (stat.S_IFLNK | 0o777) << 16
            archive.writestr(link, "wrt-001.md")
    return output.getvalue()


PACK = {
    "id": "writing-task-2",
    "title": "Writing Task 2",
    "description": "Original learning source.",
    "language": "en",
    "source_count": 1,
}
VERSION = {
    "version": "0.1.0",
    "release_url": "https://github.com/mojtaba-arvin/open-ielts-strategy/releases/tag/notebooklm-writing-task-2-v0.1.0",
}


class NotebookLMImportPageTests(unittest.TestCase):
    def test_page_embeds_complete_source_text_and_provenance(self):
        page = render_import_page(PACK, VERSION, archive_bytes(), "https://example.test/import/writing-task-2/0.1.0/")
        self.assertIn("<h1>Writing Task 2</h1>", page)
        self.assertIn("<h2>1. Start Here</h2>", page)
        self.assertIn("Learn the key strategy.", page)
        self.assertIn("Source ID: wrt-001", page)
        self.assertIn("https://github.com/mojtaba-arvin/open-ielts-strategy/releases/tag/", page)

    def test_source_html_is_escaped_not_executable(self):
        page = render_import_page(PACK, VERSION, archive_bytes("# Safe\n\n<script>alert(1)</script>"), "https://example.test/import/")
        self.assertIn("&lt;script&gt;alert(1)&lt;/script&gt;", page)
        self.assertNotIn("<script>alert(1)</script>", page)

    def test_digest_mismatch_blocks_page(self):
        damaged = archive_bytes("# Start Here\n\nTampered source content.\n", digest_override="0" * 64)
        with self.assertRaisesRegex(ImportPageError, "source digest mismatch"):
            render_import_page(PACK, VERSION, damaged, "https://example.test/import/")

    def test_source_count_mismatch_blocks_page(self):
        with self.assertRaisesRegex(ImportPageError, "source count"):
            render_import_page({**PACK, "source_count": 2}, VERSION, archive_bytes(), "https://example.test/import/")

    def test_pack_identity_mismatch_blocks_page(self):
        with self.assertRaisesRegex(ImportPageError, "identity"):
            render_import_page(PACK, {**VERSION, "version": "0.2.0"}, archive_bytes(), "https://example.test/import/")

    def test_noncanonical_archive_paths_are_rejected(self):
        for name in ("sources//wrt-001.md", "sources/./wrt-001.md", "./manifest.json", "sources/wrt-001.md/"):
            with self.subTest(name=name):
                with self.assertRaisesRegex(ImportPageError, "unsafe|non-canonical|regular files"):
                    render_import_page(PACK, VERSION, archive_bytes(archive_name=name), "https://example.test/import/")

    def test_non_regular_archive_entries_are_rejected(self):
        with self.assertRaisesRegex(ImportPageError, "symbolic links"):
            render_import_page(PACK, VERSION, archive_bytes(symlink=True), "https://example.test/import/")

    def test_unmanifested_files_are_rejected(self):
        with self.assertRaisesRegex(ImportPageError, "unmanifested"):
            render_import_page(PACK, VERSION, archive_bytes(extra_entries=[("sources/extra.md", "# Extra")]), "https://example.test/import/")

    def test_metadata_is_escaped_in_html_attributes(self):
        pack = {
            **PACK,
            "description": 'quoted " metadata',
            "language": 'en" onload="alert(1)',
        }
        page = render_import_page(pack, VERSION, archive_bytes(), "https://example.test/import/")
        self.assertIn('content="quoted &quot; metadata"', page)
        self.assertIn('<html lang="en&quot; onload=&quot;alert(1)">', page)
        self.assertNotIn('<html lang="en" onload=', page)

    def test_duplicate_source_ids_block_page(self):
        with self.assertRaisesRegex(ImportPageError, "duplicate source ID"):
            render_import_page(
                {**PACK, "source_count": 2},
                VERSION,
                archive_bytes(second_source_id="wrt-001"),
                "https://example.test/import/",
            )

    def test_missing_source_id_blocks_page(self):
        with self.assertRaisesRegex(ImportPageError, "missing a source ID"):
            render_import_page(
                PACK, VERSION, archive_bytes(source_id=None), "https://example.test/import/"
            )

    def test_source_id_is_escaped_in_html_attributes(self):
        malicious_id = 'wrt-001" onmouseover="alert(1)'
        page = render_import_page(
            PACK, VERSION, archive_bytes(source_id=malicious_id), "https://example.test/import/"
        )
        self.assertIn('id="wrt-001&quot; onmouseover=&quot;alert(1)"', page)
        self.assertNotIn('id="wrt-001" onmouseover=', page)

    def test_release_url_must_be_a_github_release_for_this_repository(self):
        for release_url in (
            "javascript:alert(1)",
            "https://evil.example/releases/tag/v0.1.0",
            "https://github.com/attacker/repo/releases/tag/v0.1.0",
        ):
            with self.subTest(release_url=release_url):
                with self.assertRaisesRegex(ImportPageError, "release URL"):
                    render_import_page(
                        PACK, {**VERSION, "release_url": release_url},
                        archive_bytes(), "https://example.test/import/"
                    )

    def test_invalid_archive_blocks_page(self):
        with self.assertRaisesRegex(ImportPageError, "invalid Pack ZIP"):
            render_import_page(PACK, VERSION, b"not a zip", "https://example.test/import/")


if __name__ == "__main__":
    unittest.main()
