import json
import unittest
from pathlib import Path

from open_ielts_strategy.agent_routing import route_request
from open_ielts_strategy.agent_orchestrator import plan_request

ROOT = Path(__file__).resolve().parents[1]
LOCK = json.loads((ROOT / "skills.lock").read_text(encoding="utf-8"))
ROUTING = json.loads((ROOT / "skills/routing.json").read_text(encoding="utf-8"))


class AgentRoutingTests(unittest.TestCase):
    def test_transcript_curation_routes_exclusively(self):
        route = route_request("Extract every useful point from this podcast transcript.", ROUTING, LOCK)
        self.assertEqual(route.status, "selected")
        self.assertEqual(route.selected, ("ielts-knowledge-curator",))

    def test_skill_authoring_routes_to_meta_skill(self):
        route = route_request("Create a new agent skill and update skill evals.", ROUTING, LOCK)
        self.assertEqual(route.selected, ("ielts-skill-authoring",))

    def test_multi_skill_request_composes_specialists(self):
        route = route_request("Give me writing feedback and speaking transcript feedback.", ROUTING, LOCK)
        self.assertEqual(set(route.selected), {"ielts-writing-feedback", "ielts-speaking-transcript-feedback"})
        self.assertEqual(set(route.dependency_order), set(route.selected))

    def test_speaking_transcript_feedback_requires_transcript_context(self):
        route = route_request(
            "Please review my own IELTS Speaking transcript: [synthetic response].",
            ROUTING,
            LOCK,
        )
        self.assertIn("ielts-speaking-transcript-feedback", route.selected)

    def test_pronunciation_request_without_transcript_does_not_route(self):
        route = route_request("Give me pronunciation feedback on this speaking answer.", ROUTING, LOCK)
        self.assertNotIn("ielts-speaking-transcript-feedback", route.selected)

    def test_live_speaking_practice_does_not_route_to_transcript_feedback(self):
        route = route_request("Help me practise fluency for IELTS Speaking Part 2.", ROUTING, LOCK)
        self.assertNotIn("ielts-speaking-transcript-feedback", route.selected)

    def test_reading_true_false_not_given_route(self):
        route = route_request("Help me with True, False, and Not Given questions.", ROUTING, LOCK)
        self.assertIn("ielts-reading-strategy", route.selected)

    def test_unrecognized_request_abstains(self):
        route = route_request("Tell me a joke.", ROUTING, LOCK)
        self.assertEqual(route.status, "abstain")
        self.assertEqual(route.selected, ())

    def test_exclusion_prevents_false_transcript_route(self):
        route = route_request("Summarize this transcript.", ROUTING, LOCK)
        self.assertNotIn("ielts-knowledge-curator", route.selected)

    def test_explicit_skill_selection_is_respected(self):
        route = route_request("Anything", ROUTING, LOCK, ["ielts-reading-strategy"])
        self.assertEqual(route.selected, ("ielts-reading-strategy",))

    def test_unknown_explicit_skill_is_rejected(self):
        with self.assertRaisesRegex(ValueError, "registered skills"):
            route_request("Anything", ROUTING, LOCK, ["missing"])

    def test_orchestrator_returns_plan_without_model_execution(self):
        plan = plan_request("Give me reading strategy for matching headings.", ROUTING, LOCK)
        self.assertEqual(plan.status, "planned")
        self.assertIn("ielts-reading-strategy", plan.skill_order)

    def test_orchestrator_abstains_on_unmatched_request(self):
        plan = plan_request("Tell me a joke.", ROUTING, LOCK)
        self.assertEqual(plan.status, "abstain")


if __name__ == "__main__":
    unittest.main()
