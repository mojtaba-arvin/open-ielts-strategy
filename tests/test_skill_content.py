import json
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
SKILLS = ROOT / "skills"


class SkillContentTests(unittest.TestCase):
    def test_pronunciation_result_template_matches_case_inventory(self):
        cases = json.loads(
            (SKILLS / "ielts-pronunciation-practice" / "evals" / "cases.json").read_text(encoding="utf-8")
        )
        template = json.loads(
            (ROOT / "templates" / "pronunciation-skill-evaluation-results.template.json").read_text(encoding="utf-8")
        )
        self.assertEqual([row["case_id"] for row in template], [case["id"] for case in cases])
        self.assertTrue(all(row["passed"] is False for row in template))
        self.assertTrue(all(row["score"] == 0 and row["notes"] == "" for row in template))

    def test_skill_markdown_does_not_contain_escaped_line_breaks(self):
        for path in sorted(SKILLS.glob("*/SKILL.md")):
            with self.subTest(skill=path.parent.name):
                content = path.read_text(encoding="utf-8")
                self.assertNotIn(r"\n", content, f"{path.relative_to(ROOT)} contains literal escaped line breaks")


if __name__ == "__main__":
    unittest.main()
