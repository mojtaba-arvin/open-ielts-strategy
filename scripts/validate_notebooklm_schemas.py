#!/usr/bin/env python3
"""Validate NotebookLM schemas, source metadata, rights gates, and Pack builds."""

from pathlib import Path
import json
import sys
import tempfile

from jsonschema import Draft202012Validator, FormatChecker

ROOT = Path(__file__).resolve().parents[1]
if str(ROOT) not in sys.path:
    sys.path.insert(0, str(ROOT))

from scripts.notebooklm.publisher import PublicationError, build_pack
SCHEMA_FILES = (
    "edition.schema.json",
    "pack.schema.json",
    "source-metadata.schema.json",
    "manifest.schema.json",
    "edition-manifest.schema.json",
    "catalog-entry.schema.json",
)


def _errors(schema, instance, label):
    validator = Draft202012Validator(schema, format_checker=FormatChecker())
    errors = sorted(
        validator.iter_errors(instance),
        key=lambda item: tuple(str(part) for part in item.path),
    )
    return [f"{label} at {'/'.join(str(part) for part in error.path)}: {error.message}" for error in errors]


def _read_json(path):
    try:
        return json.loads(path.read_text(encoding="utf-8"))
    except (OSError, json.JSONDecodeError) as exc:
        raise ValueError(f"unable to read {path}: {exc}") from exc


def validate_repository(root: Path = ROOT):
    root = Path(root).resolve()
    schema_dir = root / "notebooklm" / "schemas"
    schemas = {}
    errors = []

    for filename in SCHEMA_FILES:
        path = schema_dir / filename
        try:
            schema = _read_json(path)
            if schema.get("$schema") != "https://json-schema.org/draft/2020-12/schema":
                raise ValueError("unsupported JSON Schema dialect")
            Draft202012Validator.check_schema(schema)
            schemas[filename] = schema
        except Exception as exc:
            errors.append(f"SCHEMA INVALID: {filename}: {exc}")
    if errors:
        return errors

    edition_path = root / "notebooklm" / "edition.json"
    pack_root = root / "notebooklm" / "packs"
    if edition_path.is_symlink():
        return ["notebooklm/edition.json must not be a symlink"]
    if not edition_path.exists():
        if pack_root.exists() and any((item / "pack.json").is_file() for item in pack_root.iterdir() if item.is_dir()):
            return ["Pack definitions exist but notebooklm/edition.json is missing"]
        return []

    try:
        edition = _read_json(edition_path)
    except ValueError as exc:
        return [str(exc)]
    errors.extend(_errors(schemas["edition.schema.json"], edition, "Edition"))
    if errors:
        return errors

    pack_ids = edition["packs"]
    if pack_root.is_symlink() or not pack_root.is_dir():
        return ["notebooklm/packs must be a regular directory"]
    discovered = {
        item.name for item in pack_root.iterdir()
        if item.is_dir() and (item / "pack.json").is_file()
    }
    if discovered != set(pack_ids):
        errors.append("Edition Pack registry must exactly match directories containing pack.json")

    with tempfile.TemporaryDirectory(prefix="notebooklm-validation-") as temporary:
        output = Path(temporary) / "builds"
        for pack_id in pack_ids:
            pack_error_start = len(errors)
            pack_dir = pack_root / pack_id
            pack_file = pack_dir / "pack.json"
            if pack_dir.is_symlink() or pack_file.is_symlink():
                errors.append(f"Pack {pack_id}: Pack directory and definition must not be symlinks")
                continue
            try:
                pack = _read_json(pack_file)
            except ValueError as exc:
                errors.append(str(exc))
                continue
            pack_errors = _errors(schemas["pack.schema.json"], pack, f"Pack {pack_id}")
            if pack_errors:
                errors.extend(pack_errors)
                continue
            if pack.get("pack_id") != pack_id or pack.get("edition_id") != edition.get("edition_id"):
                errors.append(f"Pack {pack_id}: identity does not match the Edition registry")
                continue

            seen_source_ids = set()
            for metadata_relative in pack.get("sources", []):
                relative = Path(metadata_relative)
                if relative.is_absolute() or ".." in relative.parts or not metadata_relative.startswith("metadata/"):
                    errors.append(f"Pack {pack_id}: unsafe source metadata path {metadata_relative}")
                    continue
                metadata_path = pack_dir / relative
                if metadata_path.is_symlink() or not metadata_path.is_file():
                    errors.append(f"Pack {pack_id}: source metadata file is missing or unsafe: {metadata_relative}")
                    continue
                try:
                    metadata = _read_json(metadata_path)
                except ValueError as exc:
                    errors.append(str(exc))
                    continue
                errors.extend(_errors(schemas["source-metadata.schema.json"], metadata, f"Pack {pack_id} source metadata"))
                source_id = metadata.get("source_id")
                if not isinstance(source_id, str):
                    continue
                if source_id in seen_source_ids:
                    errors.append(f"Pack {pack_id}: duplicate source_id {source_id}")
                seen_source_ids.add(source_id)

            if len(errors) > pack_error_start:
                continue
            try:
                build_pack(root, pack_id, output, "a" * 40)
            except PublicationError as exc:
                errors.append(f"Pack {pack_id} publication gate: {exc}")
    return errors


def main():
    errors = validate_repository(ROOT)
    if errors:
        for error in errors:
            print(f"NOTEBOOKLM VALIDATION FAILED: {error}", file=sys.stderr)
        return 1
    print("NOTEBOOKLM VALIDATION PASSED: schemas, registered sources, rights gates, and deterministic Pack builds")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
