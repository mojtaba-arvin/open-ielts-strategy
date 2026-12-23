from pathlib import Path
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
        }
        actual = {path.name for path in DOCS.iterdir() if path.is_file()}
        self.assertEqual(actual, allowed)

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
