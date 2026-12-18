import unittest
from open_ielts_strategy.evaluation import CaseResult, paired_outcome_summary, resolution_rate, skill_lift, validate_case

class EvaluationTests(unittest.TestCase):
    def test_resolution_rate(self):
        self.assertEqual(resolution_rate([CaseResult("a",True,1),CaseResult("b",False,0)]),0.5)
    def test_skill_lift(self):
        base=[CaseResult("a",False,0),CaseResult("b",True,1)]
        tuned=[CaseResult("a",True,1),CaseResult("b",True,1)]
        self.assertEqual(skill_lift(tuned,base),0.5)
    def test_paired_outcome_summary_reports_improvements_regressions_and_unchanged(self):
        baseline = [
            CaseResult("improved", False, 0.2),
            CaseResult("regressed", True, 1.0),
            CaseResult("unchanged", False, 0.3),
        ]
        enabled = [
            CaseResult("unchanged", False, 0.5),
            CaseResult("improved", True, 0.9),
            CaseResult("regressed", False, 0.4),
        ]
        summary = paired_outcome_summary(enabled, baseline)
        self.assertEqual(summary["improved"], 1)
        self.assertEqual(summary["regressed"], 1)
        self.assertEqual(summary["unchanged"], 1)
        self.assertAlmostEqual(summary["mean_score_delta"], 0.1)

    def test_paired_outcome_summary_requires_identical_case_ids(self):
        with self.assertRaisesRegex(ValueError, "exactly the same case IDs"):
            paired_outcome_summary(
                [CaseResult("with-only", True, 1.0)],
                [CaseResult("baseline-only", False, 0.0)],
            )

    def test_paired_outcome_summary_rejects_duplicate_case_ids(self):
        with self.assertRaisesRegex(ValueError, "duplicate case IDs"):
            paired_outcome_summary(
                [CaseResult("same", True, 1.0), CaseResult("same", False, 0.0)],
                [CaseResult("same", False, 0.0)],
            )

    def test_paired_outcome_summary_handles_empty_suites(self):
        self.assertEqual(
            paired_outcome_summary([], []),
            {"improved": 0, "regressed": 0, "unchanged": 0, "mean_score_delta": 0.0},
        )

    def test_empty_suite(self):
        self.assertEqual(resolution_rate([]),0.0)
    def test_behavioral_requires_non_empty_rubric_object(self):
        case={"id":"x","category":"behavioral","input":"x","expected":"y"}
        self.assertIn("behavioral cases require a non-empty rubric object",validate_case(case))
    def test_non_object_case_is_reported_not_crashed(self):
        self.assertEqual(validate_case(["not", "an", "object"]),["case must be a JSON object"])
    def test_required_fields_must_be_non_empty_strings(self):
        case={"id":7,"category":"boundary","input":"  ","expected":None}
        errors=validate_case(case)
        self.assertIn("id must be a non-empty string",errors)
        self.assertIn("input must be a non-empty string",errors)
        self.assertIn("expected must be a non-empty string",errors)
    def test_invalid_category_is_rejected(self):
        case={"id":"x","category":"other","input":"x","expected":"y"}
        self.assertIn("invalid category",validate_case(case))
    def test_rubric_weights_must_be_finite_positive_numbers(self):
        case={"id":"x","category":"behavioral","input":"x","expected":"y","rubric":{"criterion":True}}
        self.assertIn("rubric weight for 'criterion' must be a finite positive number",validate_case(case))
    def test_non_behavioral_rubric_must_still_be_well_formed(self):
        case={"id":"x","category":"boundary","input":"x","expected":"y","rubric":[]}
        self.assertIn("rubric must be a non-empty object when provided",validate_case(case))

if __name__=="__main__": unittest.main()
