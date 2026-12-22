#!/usr/bin/env python3
"""Publish immutable NotebookLM GitHub Releases with version/tag collision checks."""

from __future__ import annotations

import argparse
import json
import subprocess
import sys
import tempfile
from pathlib import Path


class ReleaseError(RuntimeError):
    pass


def run(command, *, cwd=None, check=True):
    result = subprocess.run(command, cwd=cwd, capture_output=True, text=True, check=False)
    if check and result.returncode != 0:
        detail = result.stderr.strip() or result.stdout.strip()
        raise ReleaseError(f"command failed ({result.returncode}): {' '.join(command)}: {detail}")
    return result


def remote_tag_exists(tag: str, cwd: Path) -> bool:
    result = run(["git", "ls-remote", "--exit-code", "--tags", "origin", f"refs/tags/{tag}"], cwd=cwd, check=False)
    if result.returncode == 0:
        return bool(result.stdout.strip())
    if result.returncode == 2:
        return False
    detail = result.stderr.strip() or result.stdout.strip()
    raise ReleaseError(f"unable to inspect remote tag {tag}: {detail}")


def existing_asset_matches(tag: str, asset_name: str, current_file: Path, temporary_root: Path) -> bool:
    destination = temporary_root / tag
    destination.mkdir(parents=True, exist_ok=False)
    result = run(["gh", "release", "download", tag, "--pattern", asset_name, "--dir", str(destination)], check=False)
    if result.returncode != 0:
        detail = result.stderr.strip() or result.stdout.strip()
        raise ReleaseError(f"tag {tag} exists but its release asset {asset_name} could not be downloaded: {detail}")
    previous = destination / asset_name
    if not previous.is_file():
        raise ReleaseError(f"existing release {tag} does not contain required asset {asset_name}")
    if asset_name == "edition-manifest.json":
        try:
            previous_data = json.loads(previous.read_text(encoding="utf-8"))
            current_data = json.loads(current_file.read_text(encoding="utf-8"))
        except json.JSONDecodeError as exc:
            raise ReleaseError(f"invalid Edition manifest while checking tag {tag}: {exc}") from exc
        previous_data.pop("source_commit", None)
        current_data.pop("source_commit", None)
        return previous_data == current_data
    return previous.read_bytes() == current_file.read_bytes()


def publish_release(tag: str, title: str, target: str, notes: Path, assets: list[Path], cwd: Path) -> None:
    command = [
        "gh", "release", "create", tag,
        *[str(path) for path in assets],
        "--target", target,
        "--title", title,
        "--notes-file", str(notes),
    ]
    run(command, cwd=cwd)
    verification = run(["gh", "release", "view", tag, "--json", "tagName"], cwd=cwd)
    if tag not in verification.stdout:
        raise ReleaseError(f"GitHub did not confirm the expected release tag {tag}")


def asset_path(output: Path, relative: str) -> Path:
    if not isinstance(relative, str) or not relative.strip():
        raise ReleaseError("release asset path must be non-empty text")
    candidate = Path(relative)
    if candidate.is_absolute() or ".." in candidate.parts:
        raise ReleaseError(f"unsafe release asset path: {relative}")
    path = output / candidate
    if path.is_symlink():
        raise ReleaseError(f"release asset must not be a symlink: {relative}")
    try:
        resolved = path.resolve(strict=True)
        resolved.relative_to(output.resolve(strict=True))
    except (OSError, ValueError) as exc:
        raise ReleaseError(f"release asset is missing or escapes output directory: {relative}") from exc
    if not resolved.is_file():
        raise ReleaseError(f"release asset is not a regular file: {relative}")
    return resolved


def publish_plan(plan_path: Path, root: Path) -> dict:
    plan = json.loads(plan_path.read_text(encoding="utf-8"))
    if not isinstance(plan, dict) or plan.get("schema_version") != 1:
        raise ReleaseError("release plan has an unsupported schema")
    if not isinstance(plan.get("packs"), list) or not isinstance(plan.get("edition"), dict):
        raise ReleaseError("release plan must include Edition and Pack objects")
    output = plan_path.resolve().parent
    pending_packs = []
    pending_edition = False

    with tempfile.TemporaryDirectory(prefix="notebooklm-release-preflight-") as temporary:
        temporary_root = Path(temporary)
        for pack in plan.get("packs", []):
            tag = pack["tag"]
            if remote_tag_exists(tag, root):
                manifest = asset_path(output, pack["manifest"])
                if not existing_asset_matches(tag, Path(pack["manifest"]).name, manifest, temporary_root):
                    raise ReleaseError(f"Pack tag {tag} already exists with different content; increment the Pack version")
                catalog_entry = asset_path(output, pack["catalog_entry"])
                if not existing_asset_matches(tag, Path(pack["catalog_entry"]).name, catalog_entry, temporary_root):
                    raise ReleaseError(f"Pack tag {tag} has a different catalog entry; increment the Pack version")
            else:
                pending_packs.append(pack)

        edition = plan["edition"]
        if remote_tag_exists(edition["tag"], root):
            current_manifest = asset_path(output, edition["manifest"])
            if not existing_asset_matches(edition["tag"], edition["manifest"], current_manifest, temporary_root):
                raise ReleaseError(f"Edition tag {edition['tag']} already exists with different composition; increment the Edition version")
        else:
            pending_edition = True

    published = []
    for pack in pending_packs:
        assets = [asset_path(output, pack[field]) for field in ("archive", "archive_checksum", "manifest", "checksums", "catalog_entry", "release_checksums")]
        publish_release(pack["tag"], pack["title"], pack["source_commit"], asset_path(output, pack["notes"]), assets, root)
        published.append(pack["tag"])

    if pending_edition:
        edition = plan["edition"]
        assets = [asset_path(output, edition[field]) for field in ("archive", "manifest", "checksums")]
        publish_release(edition["tag"], edition["title"], plan["source_commit"], asset_path(output, edition["notes"]), assets, root)
        published.append(edition["tag"])

    return {"published": published, "skipped_existing_identical": len(plan.get("packs", [])) + (0 if pending_edition else 1) - len(pending_packs)}


def main(argv=None) -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--plan", type=Path, required=True)
    parser.add_argument("--root", type=Path, default=Path(__file__).resolve().parents[2])
    args = parser.parse_args(argv)
    try:
        result = publish_plan(args.plan, args.root.resolve())
    except (ReleaseError, OSError, json.JSONDecodeError, KeyError) as exc:
        print(f"NOTEBOOKLM RELEASE BLOCKED: {exc}", file=sys.stderr)
        return 1
    print(json.dumps(result, sort_keys=True))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
