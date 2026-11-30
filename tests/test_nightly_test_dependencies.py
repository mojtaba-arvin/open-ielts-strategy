import tomllib
import unittest
from pathlib import Path


ROOT = Path(__file__).resolve().parents[1]
WORKFLOWS = ROOT / ".github" / "workflows"


class NightlyTestDependencyTests(unittest.TestCase):
    def test_test_extra_declares_pyyaml(self):
        project = tomllib.loads((ROOT / "pyproject.toml").read_text(encoding="utf-8"))
        self.assertIn(
            "PyYAML>=6,<7",
            project["project"]["optional-dependencies"]["test"],
        )

    def test_nightly_installs_shared_test_extra_before_unit_tests(self):
        content = (WORKFLOWS / "nightly.yml").read_text(encoding="utf-8")
        install = content.index("python -m pip install '.[test]'")
        tests = content.index("python -m unittest discover -s tests -v")
        self.assertLess(install, tests)

    def test_required_ci_uses_the_same_test_extra(self):
        content = (WORKFLOWS / "ci.yml").read_text(encoding="utf-8")
        self.assertIn(
            "python -m pip install '.[http-mcp,redis-rate-limit,documents,schema-validation,test]'",
            content,
        )
        self.assertNotIn(" pyyaml", content.lower())


if __name__ == "__main__":
    unittest.main()
