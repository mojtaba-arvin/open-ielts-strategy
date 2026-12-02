import unittest
from pathlib import Path

from open_ielts_strategy.knowledge_index import KnowledgeIndex, validate_private_items

ROOT = Path(__file__).resolve().parents[1]


def record(item_id, skill, title, keywords, evidence="source_says"):
    return {
        "id": item_id, "title": title, "principle": title,
        "explanation": "Clear practice guidance.", "skills": [skill],
        "topics": ["pronunciation"], "keywords": keywords,
        "evidence_status": evidence, "review_status": "needs_review",
    }


class KnowledgeIndexTests(unittest.TestCase):
    def setUp(self):
        self.index = KnowledgeIndex([
            record("a", "speaking", "Accent clarity", ["accent", "intelligibility"]),
            record("b", "writing", "Essay structure", ["paragraph", "coherence"]),
            record("c", "speaking", "Pronunciation clarity", ["clear", "sounds"], "unverified"),
        ])

    def test_lexical_search_returns_relevant_records(self):
        results = self.index.search("accent intelligibility")
        self.assertEqual([item["id"] for item in results], ["a"])

    def test_filters_restrict_results(self):
        results = self.index.search("clarity", {"skills": "speaking", "evidence_status": "unverified"})
        self.assertEqual([item["id"] for item in results], ["c"])

    def test_duplicate_ids_are_rejected(self):
        with self.assertRaisesRegex(ValueError, "duplicate"):
            KnowledgeIndex([record("a", "speaking", "One", []), record("a", "writing", "Two", [])])

    def test_private_record_schema_validation_and_relationship_integrity(self):
        item = {
            "id": "sample.item", "title": "Sample", "principle": "One useful principle.",
            "explanation": "A self-contained explanation.", "knowledge_type": "principle",
            "skills": ["speaking"], "topics": ["fluency"], "evidence_status": "source_says",
            "applicability": {"when_to_use": [], "steps": [], "when_not_to_use": []},
            "limitations": [], "original_assets": {},
            "source_ref": {"source_id": "private-test-source"},
            "confidence": "medium", "review_status": "needs_review",
        }
        schema = ROOT / "schemas" / "private-knowledge-item.schema.json"
        self.assertEqual(validate_private_items([item], schema), [])
        item["relationships"] = [{"type": "supports", "target_id": "missing.item"}]
        self.assertTrue(any("relationship target is missing" in error for error in validate_private_items([item], schema)))

    def test_empty_query_is_rejected(self):
        with self.assertRaisesRegex(ValueError, "non-empty"):
            self.index.search("  ")


if __name__ == "__main__":
    unittest.main()
