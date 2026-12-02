"""Print an offline Agent Skill route plan; no model or network calls."""
from __future__ import annotations

import argparse
import json
from pathlib import Path

from open_ielts_strategy.agent_orchestrator import plan_request

ROOT = next(
    (candidate for candidate in (Path.cwd(), Path(__file__).resolve().parents[1]) if (candidate / "skills.lock").is_file()),
    Path.cwd(),
)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("request", help="User intent to route")
    parser.add_argument("--skill", action="append", dest="skills", help="Explicit skill ID; may be repeated")
    args = parser.parse_args()
    lock = json.loads((ROOT / "skills.lock").read_text(encoding="utf-8"))
    routing = json.loads((ROOT / "skills" / "routing.json").read_text(encoding="utf-8"))
    plan = plan_request(args.request, routing, lock, explicit_skills=args.skills)
    print(json.dumps({
        "status": plan.status,
        "selected": list(plan.route.selected),
        "reasons": {skill: list(reasons) for skill, reasons in plan.route.reasons},
        "excluded": {skill: list(reasons) for skill, reasons in plan.route.excluded},
        "dependency_order": list(plan.skill_order),
        "gate": {"decision": plan.gate.decision, "codes": [item.code for item in plan.gate.outcomes]},
        "model_executed": False,
    }, ensure_ascii=False, indent=2))
    return 0 if plan.status == "planned" else 2


if __name__ == "__main__":
    raise SystemExit(main())
