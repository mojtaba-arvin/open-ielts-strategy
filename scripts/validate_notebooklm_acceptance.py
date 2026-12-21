#!/usr/bin/env python3
"""Validate NotebookLM manual acceptance reports without claiming to run NotebookLM."""

import argparse
import json
import sys
from pathlib import Path

from jsonschema import Draft202012Validator, FormatChecker

ROOT = Path(__file__).resolve().parents[1]
SCHEMA_PATH = ROOT / "notebooklm" / "schemas" / "acceptance-report.schema.json"
REQUIRED_CASES = {
    "source_map",
    "grounded_qa",
    "citation_verification",
    "source_comparison",
    "retrieval_quiz",
    "studio_output",
}


def validate_report(report, schema):
    errors = sorted(Draft202012Validator(schema, format_checker=FormatChecker()).iter_errors(report), key=lambda item: tuple(str(part) for part in item.path))
    messages = ["/".join(str(part) for part in error.path) + ": " + error.message for error in errors]
    if messages:
        return messages
    cases = report["test_cases"]
    ids = [case["id"] for case in cases]
    if set(ids) != REQUIRED_CASES or len(ids) != len(REQUIRED_CASES):
        return ["test_cases must contain each of the six required IDs exactly once"]
    all_pass = all(case["status"] == "pass" for case in cases)
    if report["status"] == "pass" and not all_pass:
        return ["report status cannot be pass unless every required test case passes"]
    if report["status"] == "pass" and (not report["tested_at"] or not report["source_set"]):
        return ["a passing report requires tested_at and a non-empty source_set"]
    if report["status"] == "pass" and len(report["source_set"]) != report["pack"]["source_count"]:
        return ["a passing report source_set must match pack.source_count"]
    if report["status"] == "not_run" and any(case["status"] != "not_run" for case in cases):
        return ["not_run report must not contain partially asserted test outcomes"]
    return []


def main(argv=None):
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--report", type=Path, action="append", default=[])
    parser.add_argument("--require-pass", action="store_true")
    args = parser.parse_args(argv)
    try:
        schema = json.loads(SCHEMA_PATH.read_text(encoding="utf-8"))
        Draft202012Validator.check_schema(schema)
    except Exception as exc:
        print(f"ACCEPTANCE SCHEMA INVALID: {exc}", file=sys.stderr)
        return 1
    reports = args.report or [ROOT / "notebooklm" / "acceptance" / "report.template.json"]
    for path in reports:
        try:
            report = json.loads(path.read_text(encoding="utf-8"))
        except (OSError, json.JSONDecodeError) as exc:
            print(f"ACCEPTANCE REPORT INVALID: {path}: {exc}", file=sys.stderr)
            return 1
        errors = validate_report(report, schema)
        if errors:
            for error in errors:
                print(f"{path}: {error}", file=sys.stderr)
            return 1
        if args.require_pass and report["status"] != "pass":
            print(f"ACCEPTANCE NOT VERIFIED: {path} is {report['status']}", file=sys.stderr)
            return 1
    print(f"ACCEPTANCE REPORTS VALIDATED: {len(reports)} (validation does not run NotebookLM)")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
