from pathlib import Path
import re
import unittest


ROOT = Path(__file__).resolve().parents[1]
DOCS = ROOT / "docs"


class DocumentationStructureTests(unittest.TestCase):
    def test_docs_root_contains_only_deliberate_entry_points(self):
        allowed = {
            "README.md",
            "quickstart.md",
            "chat-first-skill-workflow.md",
            "sample-writing-session.md",
            "roadmap.md",
            "folder-disposition.md",
            "branch-naming-policy.md",
        }
        actual = {path.name for path in DOCS.iterdir() if path.is_file()}
        self.assertEqual(actual, allowed)

    def test_documentation_index_links_resolve_locally(self):
        indexes = {DOCS / "README.md", *DOCS.rglob("README.md")}
        for index in indexes:
            content = index.read_text(encoding="utf-8")
            for target in re.findall(r"\[[^\]]+\]\(([^)]+)\)", content):
                if target.startswith(("http://", "https://", "mailto:", "tel:", "#")):
                    continue
                relative = target.split("#", 1)[0].split("?", 1)[0]
                if not relative:
                    continue
                resolved = (index.parent / relative).resolve()
                with self.subTest(index=index.relative_to(ROOT), target=target):
                    self.assertTrue(resolved.exists(), f"{index.relative_to(ROOT)} -> {target}")

    def test_domain_indexes_exist(self):
        for relative in (
            "curation/README.md",
            "evaluation/README.md",
            "governance/README.md",
            "knowledge/README.md",
            "learner/README.md",
            "legacy/README.md",
            "release/README.md",
        ):
            with self.subTest(path=relative):
                self.assertTrue((DOCS / relative).is_file(), relative)


if __name__ == "__main__":
    unittest.main()
