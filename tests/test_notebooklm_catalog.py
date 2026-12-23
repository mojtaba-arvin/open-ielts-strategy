import unittest

from scripts.build_notebooklm_catalog import CatalogError, build_catalog


REPOSITORY = "mojtaba-arvin/open-ielts-strategy"


def release(pack_id, version, *, draft=False, prerelease=False):
    tag = f"notebooklm-{pack_id}-v{version}"
    return {
        "tag_name": tag,
        "html_url": f"https://github.com/{REPOSITORY}/releases/tag/{tag}",
        "draft": draft,
        "prerelease": prerelease,
        "assets": [{"name": "catalog-entry.json"}, {"name": f"{pack_id}-v{version}.zip"}, {"name": f"{pack_id}-archive.sha256"}],
    }


def entry(pack_id, version):
    tag = f"notebooklm-{pack_id}-v{version}"
    base = f"https://github.com/{REPOSITORY}/releases/download/{tag}"
    return {
        "schema_version": 1,
        "id": pack_id,
        "title": pack_id.title(),
        "description": f"{pack_id} learning Pack.",
        "language": "en",
        "status": "released",
        "version": version,
        "source_count": 12,
        "release_tag": tag,
        "release_url": f"https://github.com/{REPOSITORY}/releases/tag/{tag}",
        "asset_url": f"{base}/{pack_id}-v{version}.zip",
        "checksum_url": f"{base}/{pack_id}-archive.sha256",
        "compatibility_status": "not_tested",
    }


class NotebookLMCatalogTests(unittest.TestCase):
    def test_selects_highest_stable_pack_release_and_ignores_edition_tags(self):
        releases = [
            {"tag_name": "notebooklm-v0.1.0", "html_url": "https://github.com/example/repo/releases/tag/notebooklm-v0.1.0", "assets": []},
            release("writing", "1.0.0"),
            release("writing", "1.2.0"),
            release("reading", "0.1.0"),
            release("writing", "9.0.0", draft=True),
            release("writing", "8.0.0", prerelease=True),
        ]
        downloaded = []

        def download(tag):
            downloaded.append(tag)
            match = __import__("re").fullmatch(r"notebooklm-([a-z0-9-]+)-v([0-9]+\.[0-9]+\.[0-9]+)", tag)
            return entry(match.group(1), match.group(2))

        catalog = build_catalog(
            releases, download, REPOSITORY,
            revoked_tags={"notebooklm-writing-v1.0.0"},
        )
        self.assertEqual([item["id"] for item in catalog["packs"]], ["reading", "writing"])
        self.assertEqual(catalog["packs"][1]["version"], "1.2.0")
        self.assertEqual([item["version"] for item in catalog["packs"][1]["versions"]], ["1.2.0"])
        self.assertEqual(len(downloaded), 2)
        self.assertEqual(catalog["status"], "released")

    def test_catalog_entry_must_match_release_tag(self):
        releases = [release("writing", "1.0.0")]

        def download(tag):
            value = entry("writing", "1.0.0")
            value["release_tag"] = "notebooklm-writing-v0.9.0"
            return value

        with self.assertRaisesRegex(CatalogError, "release_tag does not match"):
            build_catalog(releases, download, REPOSITORY)

    def test_pack_release_without_catalog_asset_blocks_catalog(self):
        item = release("writing", "1.0.0")
        item["assets"] = []
        with self.assertRaisesRegex(CatalogError, "catalog-entry.json Release asset is missing"):
            build_catalog([item], lambda tag: entry("writing", "1.0.0"), REPOSITORY)

    def test_empty_release_list_returns_planned_catalog(self):
        catalog = build_catalog([], lambda tag: None, REPOSITORY)
        self.assertEqual(catalog, {
            "schema_version": 1,
            "edition_id": "notebooklm",
            "status": "planned",
            "packs": [],
        })


if __name__ == "__main__":
    unittest.main()
