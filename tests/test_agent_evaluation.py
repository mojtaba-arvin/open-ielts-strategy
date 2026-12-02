import unittest

from open_ielts_strategy.agent_evaluation import score_reference_coverage


class AgentEvaluationTests(unittest.TestCase):
    def test_no_reference_means_no_claimed_score(self):
        report = score_reference_coverage(None, ["x", "y"])
        self.assertEqual(report.status, "not_measured")
        self.assertIsNone(report.recall)
        self.assertIsNone(report.precision)

    def test_coverage_metrics_require_adjudication(self):
        report = score_reference_coverage(["a", "b", "c"], ["x", "y"])
        self.assertEqual(report.status, "not_measured")
        self.assertEqual(report.omissions, ("a", "b", "c"))

    def test_precision_recall_and_f1_from_human_mapping(self):
        report = score_reference_coverage(
            ["a", "b", "c"], ["x", "y", "z"],
            [("x", "a"), ("y", "b")],
        )
        self.assertAlmostEqual(report.precision, 2 / 3)
        self.assertAlmostEqual(report.recall, 2 / 3)
        self.assertAlmostEqual(report.f1, 2 / 3)
        self.assertEqual(report.omissions, ("c",))
        self.assertEqual(report.unsupported, ("z",))

    def test_one_to_one_mapping_is_required(self):
        with self.assertRaisesRegex(ValueError, "one-to-one"):
            score_reference_coverage(["a"], ["x", "y"], [("x", "a"), ("y", "a")])

    def test_unknown_adjudicated_id_is_rejected(self):
        with self.assertRaisesRegex(ValueError, "unknown item"):
            score_reference_coverage(["a"], ["x"], [("missing", "a")])


if __name__ == "__main__":
    unittest.main()
