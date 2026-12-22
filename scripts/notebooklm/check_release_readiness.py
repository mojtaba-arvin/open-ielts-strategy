#!/usr/bin/env python3
"""Decide whether a complete NotebookLM Edition is registered for release."""

from __future__ import annotations

import argparse
import json
import os
import sys
from pathlib import Path


REPO_ROOT = Path(__file__).resolve().parents[2]


class ReleaseReadinessError(ValueError):
    """Raised when an Edition or Pack registration is incomplete."""


def release_is_ready(root: Path = REPO_ROOT) -> bool:
    root = Path(root).resolve()
    edition_path = root / "notebooklm" / "edition.json"
    pack_root = root / "notebooklm" / "packs"

    if edition_path.is_symlink():
        raise ReleaseReadinessError("notebooklm/edition.json must not be a symlink")
    if pack_root.is_symlink():
        raise ReleaseReadinessError("notebooklm/packs must not be a symlink")
    if pack_root.exists() and not pack_root.is_dir():
        raise ReleaseReadinessError("notebooklm/packs must be a regular directory")

    manifests = sorted(pack_root.glob("*/pack.json")) if pack_root.is_dir() else []
    for manifest in manifests:
        if manifest.is_symlink() or not manifest.is_file():
            raise ReleaseReadinessError(f"{manifest.relative_to(root)} must be a regular file")

    has_edition = edition_path.exists()
    has_packs = bool(manifests)
    if not has_edition and not has_packs:
        return False
    if has_packs and not has_edition:
        raise ReleaseReadinessError("Pack manifests exist but notebooklm/edition.json is missing")
    if has_edition and not edition_path.is_file():
        raise ReleaseReadinessError("notebooklm/edition.json must be a regular file")
    if has_edition and not has_packs:
        raise ReleaseReadinessError("notebooklm/edition.json exists but no Pack manifests are registered")

    try:
        edition = json.loads(edition_path.read_text(encoding="utf-8"))
    except (OSError, json.JSONDecodeError) as exc:
        raise ReleaseReadinessError(f"unable to read notebooklm/edition.json: {exc}") from exc
    if not isinstance(edition, dict):
        raise ReleaseReadinessError("notebooklm/edition.json must contain a JSON object")

    pack_ids = edition.get("packs")
    if (
        not isinstance(pack_ids, list)
        or not pack_ids
        or any(not isinstance(item, str) or not item.strip() for item in pack_ids)
    ):
        raise ReleaseReadinessError("Edition must register at least one non-empty Pack ID")
    if len(pack_ids) != len(set(pack_ids)):
        raise ReleaseReadinessError("Edition Pack IDs must be unique")

    discovered = {manifest.parent.name for manifest in manifests}
    if discovered != set(pack_ids):
        raise ReleaseReadinessError(
            "Edition Pack registry must exactly match directories containing pack.json"
        )
    return True


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--root", type=Path, default=REPO_ROOT)
    parser.add_argument(
        "--github-output",
        type=Path,
        default=Path(os.environ["GITHUB_OUTPUT"]) if os.environ.get("GITHUB_OUTPUT") else None,
    )
    args = parser.parse_args(argv)
    try:
        ready = release_is_ready(args.root)
    except (ReleaseReadinessError, OSError) as exc:
        print(f"NOTEBOOKLM RELEASE READINESS FAILED: {exc}", file=sys.stderr)
        return 1

    value = "true" if ready else "false"
    if args.github_output is not None:
        with args.github_output.open("a", encoding="utf-8") as output:
            output.write(f"ready={value}\n")
    if ready:
        print("NOTEBOOKLM RELEASE READY: Edition and Pack manifests are registered")
    else:
        print("NOTEBOOKLM RELEASE SKIPPED: no Edition or Pack content is registered")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
