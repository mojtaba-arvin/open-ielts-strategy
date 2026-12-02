import unittest

from open_ielts_strategy.knowledge_index import KnowledgeIndex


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

    def test_empty_query_is_rejected(self):
        with self.assertRaisesRegex(ValueError, "non-empty"):
            self.index.search("  ")


if __name__ == "__main__":
    unittest.main()
