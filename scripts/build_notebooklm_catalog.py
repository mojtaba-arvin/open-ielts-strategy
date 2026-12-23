#!/usr/bin/env python3
"""Build the public Pages Pack catalog from immutable GitHub Release assets."""

from __future__ import annotations

import argparse
import json
import os
import re
import subprocess
import sys
import tempfile
from pathlib import Path
from urllib.parse import urlparse

TAG_PATTERN = re.compile(
    r"^notebooklm-(?P<pack_id>[a-z0-9]+(?:-[a-z0-9]+)*)-v"
    r"(?P<version>(?:0|[1-9][0-9]*)\.(?:0|[1-9][0-9]*)\.(?:0|[1-9][0-9]*))$"
)


class CatalogError(ValueError):
    pass


def semver_key(version: str):
    return tuple(int(part) for part in version.split("."))


def validate_entry(entry: dict, pack_id: str, version: str, tag: str, release_url: str, repository: str):
    if not isinstance(entry, dict):
        raise CatalogError(f"{tag}: catalog entry must be an object")
    expected = {
        "schema_version": 1,
        "id": pack_id,
        "version": version,
        "release_tag": tag,
        "release_url": release_url,
        "status": "released",
    }
    for field, value in expected.items():
        if entry.get(field) != value:
            raise CatalogError(f"{tag}: catalog entry field {field} does not match the Release")
    for field in ("title", "description", "language"):
        if not isinstance(entry.get(field), str) or not entry[field].strip():
            raise CatalogError(f"{tag}: catalog entry {field} must be non-empty text")
    if type(entry.get("source_count")) is not int or entry["source_count"] < 1:
        raise CatalogError(f"{tag}: source_count must be a positive integer")
    if entry.get("compatibility_status") not in {"not_tested", "verified"}:
        raise CatalogError(f"{tag}: invalid compatibility_status")
    download_prefix = f"https://github.com/{repository}/releases/download/{tag}/"
    for field in ("asset_url", "checksum_url"):
        value = entry.get(field)
        if not isinstance(value, str) or not value.startswith(download_prefix):
            raise CatalogError(f"{tag}: {field} must reference an asset in this Release")
    if not entry["asset_url"].endswith(".zip") or not entry["checksum_url"].endswith(".sha256"):
        raise CatalogError(f"{tag}: download links must identify the Pack ZIP and its checksum")


def build_catalog(releases: list[dict], download_entry, repository: str, revoked_tags=None) -> dict:
    revoked_tags = set(revoked_tags or ())
    versions_by_pack = {}
    for release in releases:
        if release.get("draft") or release.get("prerelease"):
            continue
        tag = release.get("tag_name")
        if not isinstance(tag, str) or tag in revoked_tags:
            continue
        match = TAG_PATTERN.fullmatch(tag)
        if not match:
            continue
        pack_id = match.group("pack_id")
        version = match.group("version")
        release_url = release.get("html_url")
        if not isinstance(release_url, str) or not release_url.startswith(
            f"https://github.com/{repository}/releases/tag/"
        ):
            raise CatalogError(f"{tag}: Release URL is missing or points outside this repository")
        asset_names = {
            asset.get("name") for asset in release.get("assets", []) if isinstance(asset, dict)
        }
        if "catalog-entry.json" not in asset_names:
            raise CatalogError(f"{tag}: required catalog-entry.json Release asset is missing")
        entry = download_entry(tag)
        validate_entry(entry, pack_id, version, tag, release_url, repository)
        archive_name = Path(urlparse(entry["asset_url"]).path).name
        checksum_name = Path(urlparse(entry["checksum_url"]).path).name
        if archive_name not in asset_names or checksum_name not in asset_names:
            raise CatalogError(f"{tag}: Pack ZIP or checksum asset is missing from the Release")
        record = {
            "id": entry["id"],
            "title": entry["title"],
            "description": entry["description"],
            "language": entry["language"],
            "status": entry["status"],
            "version": entry["version"],
            "source_count": entry["source_count"],
            "release_tag": tag,
            "release_url": entry["release_url"],
            "asset_url": entry["asset_url"],
            "checksum_url": entry["checksum_url"],
            "compatibility_status": entry["compatibility_status"],
        }
        versions_by_pack.setdefault(pack_id, []).append(record)

    packs = []
    for pack_id, versions in sorted(versions_by_pack.items()):
        versions.sort(key=lambda item: semver_key(item["version"]))
        latest = dict(versions[-1])
        latest["versions"] = versions
        packs.append(latest)

    return {
        "schema_version": 1,
        "edition_id": "notebooklm",
        "status": "released" if packs else "planned",
        "packs": packs,
    }

def gh_json_lines(repository: str) -> list[dict]:
    result = subprocess.run(
        ["gh", "api", "--paginate", "--slurp", f"repos/{repository}/releases?per_page=100"],
        check=False,
        capture_output=True,
        text=True,
    )
    if result.returncode != 0:
        detail = result.stderr.strip() or result.stdout.strip()
        raise CatalogError(f"unable to list GitHub Releases: {detail}")
    try:
        payload = json.loads(result.stdout)
    except json.JSONDecodeError as exc:
        raise CatalogError(f"GitHub Release API returned invalid JSON: {exc}") from exc
    if not isinstance(payload, list):
        raise CatalogError("GitHub Release API response must be an array")
    if payload and all(isinstance(page, list) for page in payload):
        return [release for page in payload for release in page]
    if all(isinstance(release, dict) for release in payload):
        return payload
    raise CatalogError("GitHub Release API response has an unsupported pagination shape")


def main(argv=None) -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--repository", default=os.environ.get("GITHUB_REPOSITORY", "mojtaba-arvin/open-ielts-strategy"))
    parser.add_argument("--output", type=Path, required=True)
    parser.add_argument(
        "--revocations",
        type=Path,
        default=Path(__file__).resolve().parents[1] / "notebooklm" / "revoked-releases.json",
    )
    args = parser.parse_args(argv)
    if not re.fullmatch(r"[A-Za-z0-9_.-]+/[A-Za-z0-9_.-]+", args.repository):
        print("NOTEBOOKLM CATALOG BLOCKED: repository must be owner/name", file=sys.stderr)
        return 1
    try:
        releases = gh_json_lines(args.repository)
        revocation_data = json.loads(args.revocations.read_text(encoding="utf-8"))
        revoked_tags = revocation_data.get("revoked_release_tags") if isinstance(revocation_data, dict) else None
        if not isinstance(revocation_data, dict) or revocation_data.get("schema_version") != 1 or not isinstance(revoked_tags, list) or any(
            not isinstance(tag, str) or not TAG_PATTERN.fullmatch(tag) for tag in revoked_tags
        ):
            raise CatalogError("revocation registry must contain schema_version 1 and canonical release tags")
        with tempfile.TemporaryDirectory(prefix="notebooklm-catalog-") as temporary:
            temporary_root = Path(temporary)

            def download_entry(tag):
                destination = temporary_root / tag
                destination.mkdir(parents=True, exist_ok=False)
                result = subprocess.run(
                    ["gh", "release", "download", tag, "--pattern", "catalog-entry.json", "--dir", str(destination)],
                    check=False,
                    capture_output=True,
                    text=True,
                )
                if result.returncode != 0:
                    detail = result.stderr.strip() or result.stdout.strip()
                    raise CatalogError(f"{tag}: unable to download catalog-entry.json: {detail}")
                path = destination / "catalog-entry.json"
                try:
                    value = json.loads(path.read_text(encoding="utf-8"))
                except (OSError, json.JSONDecodeError) as exc:
                    raise CatalogError(f"{tag}: invalid catalog-entry.json: {exc}") from exc
                return value

            catalog = build_catalog(releases, download_entry, args.repository, revoked_tags)
        args.output.parent.mkdir(parents=True, exist_ok=True)
        args.output.write_text(json.dumps(catalog, ensure_ascii=False, sort_keys=True, indent=2) + "\n", encoding="utf-8")
    except (CatalogError, OSError, json.JSONDecodeError) as exc:
        print(f"NOTEBOOKLM CATALOG BLOCKED: {exc}", file=sys.stderr)
        return 1
    print(f"NOTEBOOKLM CATALOG BUILT: {len(catalog['packs'])} Pack(s)")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
