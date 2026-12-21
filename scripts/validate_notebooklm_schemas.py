#!/usr/bin/env python3
"""Meta-validate the NotebookLM Edition JSON schemas."""

from pathlib import Path
import json
import sys

from jsonschema import Draft202012Validator, FormatChecker

ROOT = Path(__file__).resolve().parents[1]
SCHEMA_DIR = ROOT / "notebooklm" / "schemas"
SCHEMA_FILES = (
    "edition.schema.json",
    "pack.schema.json",
    "source-metadata.schema.json",
    "manifest.schema.json",
    "acceptance-report.schema.json",
)


def main() -> int:
    schemas = []
    for filename in SCHEMA_FILES:
        path = SCHEMA_DIR / filename
        try:
            schema = json.loads(path.read_text(encoding="utf-8"))
        except (OSError, json.JSONDecodeError) as exc:
            print(f"SCHEMA VALIDATION FAILED: {filename}: {exc}", file=sys.stderr)
            return 1
        if schema.get("$schema") != "https://json-schema.org/draft/2020-12/schema":
            print(f"SCHEMA VALIDATION FAILED: {filename}: unsupported dialect", file=sys.stderr)
            return 1
        try:
            Draft202012Validator.check_schema(schema)
        except Exception as exc:
            print(f"SCHEMA VALIDATION FAILED: {filename}: {exc}", file=sys.stderr)
            return 1
        schemas.append(filename)
    print(f"SCHEMA VALIDATION PASSED: {len(schemas)} NotebookLM schemas (Draft 2020-12)")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
