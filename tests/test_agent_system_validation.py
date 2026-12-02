import json
import unittest
from pathlib import Path

from scripts.validate_agent_system import validate_agent_system_data

ROOT = Path(__file__).resolve().parents[1]


def load_inputs():
    lock = json.loads((ROOT / "skills.lock").read_text(encoding="utf-8"))
    routing = json.loads((ROOT / "skills/routing.json").read_text(encoding="utf-8"))
    cases = {entry["name"]: json.loads((ROOT / entry["evals"]).read_text(encoding="utf-8")) for entry in lock["skills"]}
    schemas = {name: json.loads((ROOT / "schemas" / name).read_text(encoding="utf-8")) for name in ("private-knowledge-item.schema.json", "learning-asset.schema.json")}
    return lock, routing, cases, schemas


class AgentSystemValidationTests(unittest.TestCase):
    def test_repository_agent_contract_is_valid(self):
        self.assertEqual(validate_agent_system_data(*load_inputs()), [])

    def test_missing_route_is_detected(self):
        lock, routing, cases, schemas = load_inputs()
        routing["routes"].pop()
        self.assertTrue(any("routing registry mismatch" in error for error in validate_agent_system_data(lock, routing, cases, schemas)))

    def test_insufficient_behavioral_cases_are_detected(self):
        lock, routing, cases, schemas = load_inputs()
        skill = lock["skills"][0]["name"]
        cases[skill] = [case for case in cases[skill] if case["category"] != "behavioral"][:4]
        self.assertTrue(any("behavioral requires at least" in error for error in validate_agent_system_data(lock, routing, cases, schemas)))


if __name__ == "__main__":
    unittest.main()
