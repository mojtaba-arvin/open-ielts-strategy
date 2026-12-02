#!/usr/bin/env python3
"""Validate the declarative Agent System contract without model or network calls."""
from __future__ import annotations

import json
from pathlib import Path

from jsonschema import Draft202012Validator

ROOT = Path(__file__).resolve().parents[1]
MINIMUM_CASES = {
    "routing_positive": 3,
    "routing_negative": 2,
    "boundary": 2,
    "behavioral": 5,
}
SCHEMAS = ("private-knowledge-item.schema.json", "learning-asset.schema.json")


def validate_agent_system_data(lock, routing, case_suites, schemas):
    errors = []
    skills = lock.get("skills") if isinstance(lock, dict) else None
    if not isinstance(skills, list):
        return ["skills.lock must contain a skills list"]
    names = [entry.get("name") for entry in skills if isinstance(entry, dict)]
    if len(names) != len(skills) or len(names) != len(set(names)):
        errors.append("skills.lock contains malformed or duplicate skill entries")
    skill_names = set(names)

    routes = routing.get("routes") if isinstance(routing, dict) else None
    if not isinstance(routes, list):
        return errors + ["routing config must contain a routes list"]
    routed = set()
    for index, route in enumerate(routes):
        if not isinstance(route, dict):
            errors.append(f"route[{index}] must be an object")
            continue
        skill = route.get("skill")
        if skill not in skill_names:
            errors.append(f"route[{index}] references unknown skill: {skill}")
        if skill in routed:
            errors.append(f"duplicate route for skill: {skill}")
        routed.add(skill)
        triggers, exclusions = route.get("triggers"), route.get("exclusions")
        if not isinstance(triggers, list) or not triggers or any(not isinstance(x, str) or not x.strip() for x in triggers):
            errors.append(f"{skill}: at least one non-empty trigger is required")
        if not isinstance(exclusions, list) or any(not isinstance(x, str) or not x.strip() for x in exclusions):
            errors.append(f"{skill}: exclusions must be a list of non-empty strings")
        if type(route.get("priority")) is not int or route["priority"] < 0:
            errors.append(f"{skill}: priority must be a non-negative integer")
        if type(route.get("exclusive")) is not bool:
            errors.append(f"{skill}: exclusive must be boolean")
    if routed != skill_names:
        errors.append(f"routing registry mismatch (missing={sorted(skill_names-routed)}, extra={sorted(routed-skill_names)})")

    if set(case_suites) != skill_names:
        errors.append("evaluation suites must exist for every registered skill")
    for skill in sorted(skill_names.intersection(case_suites)):
        cases = case_suites[skill]
        if not isinstance(cases, list):
            errors.append(f"{skill}: evaluation suite must be an array")
            continue
        ids = set()
        counts = {}
        for index, case in enumerate(cases):
            if not isinstance(case, dict):
                errors.append(f"{skill}: case[{index}] must be an object")
                continue
            case_id = case.get("id")
            if not isinstance(case_id, str) or not case_id.strip() or case_id in ids:
                errors.append(f"{skill}: case[{index}] has missing or duplicate id")
            ids.add(case_id)
            category = case.get("category")
            counts[category] = counts.get(category, 0) + 1
        for category, minimum in MINIMUM_CASES.items():
            if counts.get(category, 0) < minimum:
                errors.append(f"{skill}: {category} requires at least {minimum}; found {counts.get(category, 0)}")

    for name in SCHEMAS:
        schema = schemas.get(name)
        if not isinstance(schema, dict):
            errors.append(f"missing schema: {name}")
            continue
        try:
            Draft202012Validator.check_schema(schema)
        except Exception as exc:
            errors.append(f"{name}: invalid JSON Schema: {exc}")
    return errors


def main():
    lock = json.loads((ROOT / "skills.lock").read_text(encoding="utf-8"))
    routing = json.loads((ROOT / "skills/routing.json").read_text(encoding="utf-8"))
    case_suites = {
        entry["name"]: json.loads((ROOT / entry["evals"]).read_text(encoding="utf-8"))
        for entry in lock["skills"]
    }
    schemas = {
        name: json.loads((ROOT / "schemas" / name).read_text(encoding="utf-8"))
        for name in SCHEMAS
    }
    errors = validate_agent_system_data(lock, routing, case_suites, schemas)
    if errors:
        print("AGENT SYSTEM VALIDATION FAILED\n" + "\n".join(f"- {error}" for error in errors))
        return 1
    print(f"AGENT SYSTEM VALIDATION PASSED: {len(lock['skills'])} skills, {len(routing['routes'])} routes, {sum(map(len, case_suites.values()))} eval cases, {len(schemas)} schemas")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
