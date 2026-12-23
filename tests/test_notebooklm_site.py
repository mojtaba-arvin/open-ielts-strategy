import json
import tempfile
import unittest
from pathlib import Path

from scripts.build_notebooklm_site import SiteBuildError, build_site, validate_catalog


def catalog():
    return {"schema_version": 1, "edition_id": "notebooklm", "status": "planned", "packs": []}


class NotebookLMSiteTests(unittest.TestCase):
    def test_catalog_includes_copyable_set_goal_section(self):
        site = Path(__file__).resolve().parents[1] / "site" / "notebooklm"
        html = (site / "index.html").read_text(encoding="utf-8")
        script = (site / "app.js").read_text(encoding="utf-8")
        self.assertIn('id="set-goal"', html)
        self.assertIn('id="copy-set-goal"', html)
        self.assertIn('id="set-goal-prompt"', html)
        self.assertIn("Act as my IELTS preparation coach", html)
        self.assertIn("copy-set-goal", script)
        self.assertIn("copyText(prompt.textContent)", script)

    def test_set_goal_prompt_respects_pack_modality_boundaries(self):
        site = Path(__file__).resolve().parents[1] / "site" / "notebooklm"
        html = (site / "index.html").read_text(encoding="utf-8")
        for phrase in ("transcript-based feedback only", "text-based strategies only",
                       "do not claim to assess recordings", "Never guarantee a band score"):
            self.assertIn(phrase, html)

    def test_planned_catalog_is_valid(self):
        self.assertEqual(validate_catalog(catalog()), [])

    def test_released_pack_requires_real_release_asset_urls(self):
        data = catalog()
        data["status"] = "released"
        data["packs"] = [{
            "id": "writing", "title": "Writing", "description": "Writing pack.",
            "language": "en", "status": "released", "version": "1.0.0",
            "source_count": 12,
            "release_url": "https://github.com/mojtaba-arvin/open-ielts-strategy/releases/tag/notebooklm-writing-v1.0.0",
            "asset_url": "https://example.com/fake.zip",
            "checksum_url": "https://github.com/mojtaba-arvin/open-ielts-strategy/releases/download/tag/checksums.sha256"
        }]
        self.assertTrue(any("asset_url must point to a repository GitHub Release" in error for error in validate_catalog(data)))

    def test_site_build_copies_valid_files(self):
        with tempfile.TemporaryDirectory() as temporary:
            source = Path(temporary) / "site"
            source.mkdir()
            (source / "index.html").write_text('<html><head><link href="./styles.css"></head><body><script src="./app.js"></script></body></html>', encoding="utf-8")
            (source / "styles.css").write_text("body { margin: 0; }", encoding="utf-8")
            (source / "app.js").write_text("void 0;", encoding="utf-8")
            (source / "catalog.json").write_text(json.dumps(catalog()), encoding="utf-8")
            output = build_site(source, Path(temporary) / "output")
            self.assertTrue((output / "index.html").is_file())
            self.assertTrue((output / "catalog.json").is_file())

    def test_missing_local_asset_blocks_build(self):
        with tempfile.TemporaryDirectory() as temporary:
            source = Path(temporary) / "site"
            source.mkdir()
            (source / "index.html").write_text('<html><head><link href="./missing.css"></head></html>', encoding="utf-8")
            (source / "styles.css").write_text("body {}", encoding="utf-8")
            (source / "app.js").write_text("void 0;", encoding="utf-8")
            (source / "catalog.json").write_text(json.dumps(catalog()), encoding="utf-8")
            with self.assertRaisesRegex(SiteBuildError, "local site link target does not exist"):
                build_site(source, Path(temporary) / "output")


    def test_site_build_uses_validated_release_catalog_override(self):
        with tempfile.TemporaryDirectory() as temporary:
            source = Path(temporary) / "site"
            source.mkdir()
            (source / "index.html").write_text('<html><head><link href="./styles.css"></head><body><a href="./">Home</a><script src="./app.js"></script></body></html>', encoding="utf-8")
            (source / "styles.css").write_text("body { margin: 0; }", encoding="utf-8")
            (source / "app.js").write_text("void 0;", encoding="utf-8")
            (source / "catalog.json").write_text(json.dumps(catalog()), encoding="utf-8")
            override = Path(temporary) / "release-catalog.json"
            override_data = {
                "schema_version": 1,
                "edition_id": "notebooklm",
                "status": "released",
                "packs": [{
                    "id": "writing",
                    "title": "Writing",
                    "description": "Writing learning Pack.",
                    "language": "en",
                    "status": "released",
                    "version": "1.0.0",
                    "source_count": 12,
                    "release_url": "https://github.com/mojtaba-arvin/open-ielts-strategy/releases/tag/notebooklm-writing-v1.0.0",
                    "asset_url": "https://github.com/mojtaba-arvin/open-ielts-strategy/releases/download/notebooklm-writing-v1.0.0/writing-v1.0.0.zip",
                    "checksum_url": "https://github.com/mojtaba-arvin/open-ielts-strategy/releases/download/notebooklm-writing-v1.0.0/writing-archive.sha256"
                }]
            }
            override.write_text(json.dumps(override_data), encoding="utf-8")
            output = build_site(source, Path(temporary) / "output", override)
            published = json.loads((output / "catalog.json").read_text(encoding="utf-8"))
            self.assertEqual(published["packs"][0]["version"], "1.0.0")


if __name__ == "__main__":
    unittest.main()
