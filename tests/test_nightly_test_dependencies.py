import tomllib
import unittest
from pathlib import Path


ROOT = Path(__file__).resolve().parents[1]
WORKFLOWS = ROOT / ".github" / "workflows"
VALIDATION_EXTRA = ".[http-mcp,redis-rate-limit,documents,schema-validation,test]"


class NightlyTestDependencyTests(unittest.TestCase):
    def test_test_extra_declares_pyyaml(self):
        project = tomllib.loads((ROOT / "pyproject.toml").read_text(encoding="utf-8"))
        self.assertIn(
            "PyYAML>=6,<7",
            project["project"]["optional-dependencies"]["test"],
        )

    def test_nightly_installs_full_validation_and_test_extras_before_unit_tests(self):
        content = (WORKFLOWS / "nightly.yml").read_text(encoding="utf-8")
        install = f"python -m pip install '{VALIDATION_EXTRA}'"
        self.assertIn(install, content)
        self.assertLess(content.index(install), content.index("python -m unittest discover -s tests -v"))

    def test_required_ci_uses_the_same_dependency_extras(self):
        content = (WORKFLOWS / "ci.yml").read_text(encoding="utf-8")
        install = f"python -m pip install '{VALIDATION_EXTRA}'"
        self.assertIn(install, content)
        self.assertNotIn(" pyyaml", content.lower())


if __name__ == "__main__":
    unittest.main()
