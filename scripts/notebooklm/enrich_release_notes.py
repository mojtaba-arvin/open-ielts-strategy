#!/usr/bin/env python3
"""Enrich Pack release notes with source-ID changes from the previous immutable release."""

from __future__ import annotations

import argparse
import hashlib
import json
import re
import subprocess
import sys
import tempfile
from pathlib import Path

PACK_TAG = re.compile(
    r"^notebooklm-(?P<pack_id>[a-z0-9]+(?:-[a-z0-9]+)*)-v"
    r"(?P<version>(?:0|[1-9][0-9]*)\.(?:0|[1-9][0-9]*)\.(?:0|[1-9][0-9]*))$"
)


class ChangelogError(ValueError):
    pass


def semver_key(version):
    return tuple(int(part) for part in version.split("."))


def source_changes(current_manifest: dict, previous_manifest: dict | None):
    current = {
        source["source_id"]: json.dumps(source, sort_keys=True, ensure_ascii=False, separators=(",", ":"))
        for source in current_manifest.get("sources", [])
    }
    previous = {
        source["source_id"]: json.dumps(source, sort_keys=True, ensure_ascii=False, separators=(",", ":"))
        for source in (previous_manifest or {}).get("sources", [])
    }
    added = sorted(set(current) - set(previous))
    removed = sorted(set(previous) - set(current))
    changed = sorted(
        source_id for source_id in set(current) & set(previous)
        if current[source_id] != previous[source_id]
    )
    return {"added": added, "changed": changed, "removed": removed}


def previous_pack_tag(pack_id: str, current_version: str, releases: list[dict]):
    candidates = []
    for release in releases:
        if release.get("isDraft") or release.get("isPrerelease"):
            continue
        tag = release.get("tagName")
        if not isinstance(tag, str):
            continue
        match = PACK_TAG.fullmatch(tag)
        if not match or match.group("pack_id") != pack_id:
            continue
        version = match.group("version")
        if semver_key(version) < semver_key(current_version):
            candidates.append((semver_key(version), tag))
    return max(candidates)[1] if candidates else None


def gh_releases():
    result = subprocess.run(
        ["gh", "release", "list", "--json", "tagName,isDraft,isPrerelease", "--limit", "1000"],
        check=False,
        capture_output=True,
        text=True,
    )
    if result.returncode != 0:
        detail = result.stderr.strip() or result.stdout.strip()
        raise ChangelogError(f"unable to list previous Pack Releases: {detail}")
    try:
        payload = json.loads(result.stdout)
    except json.JSONDecodeError as exc:
        raise ChangelogError(f"GitHub Release list returned invalid JSON: {exc}") from exc
    if not isinstance(payload, list):
        raise ChangelogError("GitHub Release list must be a JSON array")
    return payload


def download_manifest(tag: str, temporary_root: Path):
    destination = temporary_root / tag
    destination.mkdir(parents=True, exist_ok=False)
    result = subprocess.run(
        ["gh", "release", "download", tag, "--pattern", "manifest.json", "--pattern", "checksums.sha256", "--dir", str(destination)],
        check=False,
        capture_output=True,
        text=True,
    )
    if result.returncode != 0:
        detail = result.stderr.strip() or result.stdout.strip()
        raise ChangelogError(f"{tag}: unable to download previous manifest: {detail}")
    try:
        manifest_path = destination / "manifest.json"
        manifest = json.loads(manifest_path.read_text(encoding="utf-8"))
        checksum_lines = (destination / "checksums.sha256").read_text(encoding="utf-8").splitlines()
        expected_digest = next(
            (line.split("  ", 1)[0] for line in checksum_lines if line.endswith("  manifest.json")),
            None,
        )
        actual_digest = hashlib.sha256(manifest_path.read_bytes()).hexdigest()
        if expected_digest != actual_digest:
            raise ChangelogError(f"{tag}: previous manifest checksum is missing or invalid")
    except (OSError, json.JSONDecodeError) as exc:
        raise ChangelogError(f"{tag}: previous manifest is missing or invalid: {exc}") from exc
    if not isinstance(manifest, dict) or not isinstance(manifest.get("sources"), list):
        raise ChangelogError(f"{tag}: previous manifest has an invalid source inventory")
    return manifest


def render_source_changes(changes, previous_tag):
    lines = ["", "## Source inventory changes", ""]
    lines.append(f"- Previous Pack release: {previous_tag}" if previous_tag else "- Previous Pack release: none (initial Pack release)")
    for label, key in (("Added source IDs", "added"), ("Changed source IDs", "changed"), ("Removed source IDs", "removed")):
        values = changes[key]
        lines.append(f"- {label}: {', '.join(values) if values else 'none'}")
    return "\n".join(lines) + "\n"


def enrich_plan(plan_path: Path, output: Path, releases: list[dict], downloader=download_manifest):
    plan = json.loads(plan_path.read_text(encoding="utf-8"))
    if not isinstance(plan, dict) or plan.get("schema_version") != 1:
        raise ChangelogError("release plan has an unsupported schema")
    enriched = []
    with tempfile.TemporaryDirectory(prefix="notebooklm-changelog-") as temporary:
        temporary_root = Path(temporary)
        for pack in plan.get("packs", []):
            current_manifest = json.loads((output / pack["manifest"]).read_text(encoding="utf-8"))
            prior_tag = previous_pack_tag(pack["id"], pack["version"], releases)
            previous_manifest = downloader(prior_tag, temporary_root) if prior_tag else None
            if previous_manifest:
                previous_match = PACK_TAG.fullmatch(prior_tag)
                previous_pack = previous_manifest.get("pack", {})
                if not previous_match or previous_pack.get("id") != pack["id"] or previous_pack.get("version") != previous_match.group("version"):
                    raise ChangelogError(f"{prior_tag}: previous manifest Pack identity does not match its tag")
            changes = source_changes(current_manifest, previous_manifest)
            notes = output / pack["notes"]
            with notes.open("a", encoding="utf-8") as handle:
                handle.write(render_source_changes(changes, prior_tag))
            enriched.append({"pack_id": pack["id"], "previous_tag": prior_tag, **changes})
    edition_notes = output / plan["edition"]["notes"]
    with edition_notes.open("a", encoding="utf-8") as handle:
        handle.write("\n## Pack versions in this Edition snapshot\n\n")
        for pack in plan.get("packs", []):
            handle.write(f"- {pack['id']}: {pack['version']} ({pack['tag']})\n")
    return enriched


def main(argv=None):
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--plan", type=Path, required=True)
    args = parser.parse_args(argv)
    try:
        output = args.plan.resolve().parent
        enriched = enrich_plan(args.plan, output, gh_releases())
    except (ChangelogError, OSError, json.JSONDecodeError, KeyError) as exc:
        print(f"NOTEBOOKLM CHANGELOG BLOCKED: {exc}", file=sys.stderr)
        return 1
    print(json.dumps(enriched, sort_keys=True))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
