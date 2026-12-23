#!/usr/bin/env python3
"""Publish versioned NotebookLM GitHub Releases and verify GitHub immutability."""

from __future__ import annotations

import argparse
import hashlib
import json
import os
import re
import subprocess
import sys
import tempfile
import zipfile
from pathlib import Path


class ReleaseError(RuntimeError):
    pass


def run(command, *, cwd=None, check=True):
    result = subprocess.run(command, cwd=cwd, capture_output=True, text=True, check=False)
    if check and result.returncode != 0:
        detail = result.stderr.strip() or result.stdout.strip()
        raise ReleaseError(
            f"command failed ({result.returncode}): {' '.join(command)}: {detail}"
        )
    return result


def remote_tag_exists(tag: str, cwd: Path) -> bool:
    result = run(
        ["git", "ls-remote", "--exit-code", "--tags", "origin", f"refs/tags/{tag}"],
        cwd=cwd,
        check=False,
    )
    if result.returncode == 0:
        return bool(result.stdout.strip())
    if result.returncode == 2:
        return False
    detail = result.stderr.strip() or result.stdout.strip()
    raise ReleaseError(f"unable to inspect remote tag {tag}: {detail}")


def download_existing_asset(tag: str, asset_name: str, temporary_root: Path) -> Path:
    if (
        not isinstance(asset_name, str)
        or not asset_name.strip()
        or Path(asset_name).name != asset_name
        or asset_name in {".", ".."}
    ):
        raise ReleaseError("release asset name must be a safe basename")
    tag_key = hashlib.sha256(tag.encode("utf-8")).hexdigest()
    destination = temporary_root / tag_key / asset_name
    destination.mkdir(parents=True, exist_ok=False)
    result = run(
        [
            "gh",
            "release",
            "download",
            tag,
            "--pattern",
            asset_name,
            "--dir",
            str(destination),
        ],
        check=False,
    )
    if result.returncode != 0:
        detail = result.stderr.strip() or result.stdout.strip()
        raise ReleaseError(
            f"tag {tag} is missing required release asset {asset_name}: {detail}"
        )
    previous = destination / asset_name
    if not previous.is_file():
        raise ReleaseError(
            f"existing release {tag} does not contain required asset {asset_name}"
        )
    return previous


def _normalized_edition_manifest(path: Path) -> dict:
    try:
        value = json.loads(path.read_text(encoding="utf-8"))
    except (OSError, json.JSONDecodeError) as exc:
        raise ReleaseError(f"invalid Edition manifest {path}: {exc}") from exc
    if not isinstance(value, dict):
        raise ReleaseError("Edition manifest must be a JSON object")
    value.pop("source_commit", None)
    return value


def existing_asset_matches(
    tag: str,
    asset_name: str,
    current_file: Path,
    temporary_root: Path,
) -> bool:
    previous = download_existing_asset(tag, asset_name, temporary_root)
    if asset_name == "edition-manifest.json":
        return _normalized_edition_manifest(previous) == _normalized_edition_manifest(
            current_file
        )
    return previous.read_bytes() == current_file.read_bytes()


def edition_archive_contents_match(previous: Path, current: Path) -> bool:
    try:
        with zipfile.ZipFile(previous) as old_archive, zipfile.ZipFile(
            current
        ) as new_archive:
            old_names = old_archive.namelist()
            new_names = new_archive.namelist()
            if (
                len(old_names) != len(set(old_names))
                or len(new_names) != len(set(new_names))
                or sorted(old_names) != sorted(new_names)
            ):
                return False
            if "edition-manifest.json" not in old_names:
                return False
            for name in sorted(old_names):
                old_bytes = old_archive.read(name)
                new_bytes = new_archive.read(name)
                if name == "edition-manifest.json":
                    old_manifest = json.loads(old_bytes.decode("utf-8"))
                    new_manifest = json.loads(new_bytes.decode("utf-8"))
                    if not isinstance(old_manifest, dict) or not isinstance(
                        new_manifest, dict
                    ):
                        return False
                    old_manifest.pop("source_commit", None)
                    new_manifest.pop("source_commit", None)
                    if old_manifest != new_manifest:
                        return False
                elif old_bytes != new_bytes:
                    return False
    except (OSError, zipfile.BadZipFile, json.JSONDecodeError, UnicodeDecodeError) as exc:
        raise ReleaseError(f"invalid existing Edition archive: {exc}") from exc
    return True


def existing_edition_archive_matches(
    tag: str,
    asset_name: str,
    current_file: Path,
    temporary_root: Path,
) -> bool:
    previous = download_existing_asset(tag, asset_name, temporary_root)
    return edition_archive_contents_match(previous, current_file)


def verify_checksum_file(checksum_file: Path, assets: list[Path]) -> None:
    try:
        lines = checksum_file.read_text(encoding="utf-8").splitlines()
    except OSError as exc:
        raise ReleaseError(f"unable to read release checksums {checksum_file}: {exc}") from exc
    entries = {}
    for line in lines:
        parts = line.strip().split(maxsplit=1)
        if len(parts) != 2:
            raise ReleaseError(f"invalid checksum entry in {checksum_file}")
        digest, name = parts
        name = name.lstrip("*")
        if len(digest) != 64 or any(
            character not in "0123456789abcdef" for character in digest
        ):
            raise ReleaseError(f"invalid SHA-256 digest in {checksum_file}")
        if name in entries:
            raise ReleaseError(f"duplicate checksum entry for {name}")
        entries[name] = digest
    expected_names = {asset.name for asset in assets}
    if set(entries) != expected_names:
        raise ReleaseError(f"checksum inventory does not match required assets in {checksum_file}")
    for asset in assets:
        actual = hashlib.sha256(asset.read_bytes()).hexdigest()
        if entries[asset.name] != actual:
            raise ReleaseError(f"checksum mismatch for {asset.name} in {checksum_file}")


def normalize_release_notes(value: str, *, pack_release: bool = False) -> str:
    """Normalize source provenance and known operational wording without relaxing content checks."""
    normalized = value.replace("\r\n", "\n").replace("\r", "\n")
    if not pack_release:
        # The repository immutability status is operational metadata, not Edition content.
        # Preserve compatibility with already-published immutable release notes without rewriting them.
        normalized = normalized.replace(
            "This is a versioned snapshot of the listed Pack versions.",
            "This is an immutable snapshot of the listed Pack versions.",
        )
        normalized = normalized.replace(
            "The repository-level immutable-release setting is enabled; verify that every newly published "
            "GitHub Release reports immutable=true. ",
            "",
        )
    lines = []
    for line in normalized.split("\n"):
        if line.startswith("- Source commit: "):
            line = "- Source commit: <source-commit>"
        elif pack_release and re.fullmatch(r"- Edition: [a-z0-9-]+ v[0-9]+\.[0-9]+\.[0-9]+", line):
            continue
        lines.append(line.rstrip())
    return "\n".join(lines).strip()

def load_legacy_mutable_release_inventory() -> dict[str, dict]:
    """Load exact identity and asset digests for Releases published before enforcement."""
    path = Path(__file__).with_name("legacy-mutable-releases.json")
    try:
        inventory = json.loads(path.read_text(encoding="utf-8"))
    except (OSError, json.JSONDecodeError) as exc:
        raise ReleaseError(f"unable to load legacy mutable Release inventory: {exc}") from exc
    if (
        not isinstance(inventory, dict)
        or inventory.get("schema_version") != 1
        or inventory.get("repository") != os.environ.get("GITHUB_REPOSITORY")
        or not isinstance(inventory.get("releases"), list)
    ):
        raise ReleaseError("legacy mutable Release inventory has an invalid schema")
    records = {}
    for record in inventory["releases"]:
        if (
            not isinstance(record, dict)
            or not isinstance(record.get("tag_name"), str)
            or type(record.get("release_id")) is not int
            or not isinstance(record.get("published_at"), str)
            or record.get("immutable") is not False
            or not isinstance(record.get("assets"), list)
        ):
            raise ReleaseError("legacy mutable Release inventory contains an invalid record")
        tag = record["tag_name"]
        if tag in records:
            raise ReleaseError(f"duplicate legacy mutable Release tag: {tag}")
        assets = []
        for asset in record["assets"]:
            if (
                not isinstance(asset, dict)
                or type(asset.get("id")) is not int
                or not isinstance(asset.get("name"), str)
                or type(asset.get("size")) is not int
                or not isinstance(asset.get("digest"), str)
                or re.fullmatch(r"sha256:[0-9a-f]{64}", asset["digest"]) is None
            ):
                raise ReleaseError(f"invalid legacy asset record for {tag}")
            assets.append({
                "id": asset["id"],
                "name": asset["name"],
                "size": asset["size"],
                "digest": asset["digest"],
            })
        if not assets or len({asset["name"] for asset in assets}) != len(assets):
            raise ReleaseError(f"invalid legacy asset inventory for {tag}")
        records[tag] = {
            "release_id": record["release_id"],
            "published_at": record["published_at"],
            "assets": sorted(assets, key=lambda asset: asset["name"]),
        }
    return records


def release_metadata_integrity_matches(metadata: dict, tag: str) -> bool:
    """Accept new Releases only when immutable; pin legacy mutable Releases exactly."""
    if not isinstance(metadata, dict) or not isinstance(metadata.get("immutable"), bool):
        return False
    legacy = load_legacy_mutable_release_inventory()
    record = legacy.get(tag)
    if record is None:
        return metadata.get("immutable") is True
    if (
        metadata.get("id") != record["release_id"]
        or metadata.get("published_at") != record["published_at"]
    ):
        return False
    actual_assets = metadata.get("assets")
    if not isinstance(actual_assets, list):
        return False
    normalized_assets = []
    for asset in actual_assets:
        if not isinstance(asset, dict):
            return False
        normalized_assets.append({
            "id": asset.get("id"),
            "name": asset.get("name"),
            "size": asset.get("size"),
            "digest": asset.get("digest"),
        })
    return sorted(normalized_assets, key=lambda asset: str(asset["name"])) == record["assets"]


def existing_release_metadata_matches(
    tag: str,
    title: str,
    notes: Path,
    cwd: Path,
    *,
    pack_release: bool = False,
) -> bool:
    result = run(
        ["gh", "api", "repos/" + os.environ["GITHUB_REPOSITORY"] + "/releases/tags/" + tag],
        cwd=cwd,
        check=False,
    )
    if result.returncode != 0:
        detail = result.stderr.strip() or result.stdout.strip()
        raise ReleaseError(f"unable to verify release metadata for {tag}: {detail}")
    try:
        metadata = json.loads(result.stdout)
        expected_body = notes.read_text(encoding="utf-8").strip()
    except (json.JSONDecodeError, OSError) as exc:
        raise ReleaseError(f"invalid release metadata for {tag}: {exc}") from exc
    if not isinstance(metadata, dict):
        raise ReleaseError(f"invalid release metadata for {tag}: expected an object")
    if not release_metadata_integrity_matches(metadata, tag):
        return False
    return (
        metadata.get("tag_name") == tag
        and metadata.get("name") == title
        and normalize_release_notes(metadata.get("body") or "", pack_release=pack_release)
        == normalize_release_notes(expected_body, pack_release=pack_release)
    )


def publish_release(
    tag: str,
    title: str,
    target: str,
    notes: Path,
    assets: list[Path],
    cwd: Path,
) -> None:
    command = [
        "gh",
        "release",
        "create",
        tag,
        *[str(path) for path in assets],
        "--target",
        target,
        "--title",
        title,
        "--notes-file",
        str(notes),
    ]
    # With assets attached, gh release create uploads them to a draft and publishes only after upload completes.
    # The API read below verifies that publication finished and GitHub marked the Release immutable.
    run(command, cwd=cwd)
    verification = run(
        ["gh", "api", "repos/" + os.environ["GITHUB_REPOSITORY"] + "/releases/tags/" + tag],
        cwd=cwd,
    )
    try:
        metadata = json.loads(verification.stdout)
        expected_body = notes.read_text(encoding="utf-8").strip()
    except (json.JSONDecodeError, OSError) as exc:
        raise ReleaseError(f"GitHub returned invalid release metadata for {tag}: {exc}") from exc
    if not isinstance(metadata, dict):
        raise ReleaseError(f"GitHub returned invalid release metadata for {tag}: expected an object")
    expected_names = [path.name for path in assets]
    if len(expected_names) != len(set(expected_names)):
        raise ReleaseError("release plan contains duplicate asset names")
    expected = set(expected_names)
    asset_records = metadata.get("assets")
    if not isinstance(asset_records, list):
        raise ReleaseError(f"GitHub returned malformed asset inventory for {tag}")
    uploaded_names = []
    for asset in asset_records:
        if not isinstance(asset, dict) or not isinstance(asset.get("name"), str) or not asset["name"]:
            raise ReleaseError(f"GitHub returned malformed asset metadata for {tag}")
        uploaded_names.append(asset["name"])
    if len(uploaded_names) != len(set(uploaded_names)):
        raise ReleaseError(f"GitHub returned duplicate release asset names for {tag}")
    uploaded = set(uploaded_names)
    missing = expected - uploaded
    unexpected = uploaded - expected
    if (
        metadata.get("tag_name") != tag
        or metadata.get("name") != title
        or normalize_release_notes(metadata.get("body") or "") != normalize_release_notes(expected_body)
        or missing
        or unexpected
    ):
        raise ReleaseError(
            f"GitHub did not confirm the complete expected release {tag}; "
            f"missing assets: {sorted(missing)}; unexpected assets: {sorted(unexpected)}"
        )
    if metadata.get("draft") is not False:
        raise ReleaseError(f"GitHub did not publish {tag}; the Release remains a draft")
    if metadata.get("immutable") is not True:
        raise ReleaseError(
            f"GitHub published {tag} as mutable; enable repository immutable releases before publishing"
        )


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
        raise ReleaseError(
            f"release asset is missing or escapes output directory: {relative}"
        ) from exc
    if not resolved.is_file():
        raise ReleaseError(f"release asset is not a regular file: {relative}")
    return resolved


def _verify_existing_pack(
    tag: str, pack: dict, output: Path, temporary_root: Path, root: Path
) -> None:
    fields = (
        "archive",
        "archive_checksum",
        "manifest",
        "checksums",
        "catalog_entry",
        "release_checksums",
    )
    for field in fields:
        current = asset_path(output, pack[field])
        asset_name = Path(pack[field]).name
        if not existing_asset_matches(tag, asset_name, current, temporary_root):
            raise ReleaseError(
                f"Pack tag {tag} already exists with different {field}; "
                "increment the Pack version"
            )
    notes = asset_path(output, pack["notes"])
    if not existing_release_metadata_matches(
        tag, pack["title"], notes, root, pack_release=True
    ):
        raise ReleaseError(f"Pack tag {tag} already exists with different release metadata")


def _verify_existing_edition(
    tag: str,
    edition: dict,
    output: Path,
    temporary_root: Path,
    root: Path,
) -> None:
    manifest = asset_path(output, edition["manifest"])
    previous_manifest = download_existing_asset(
        tag, Path(edition["manifest"]).name, temporary_root
    )
    if _normalized_edition_manifest(previous_manifest) != _normalized_edition_manifest(
        manifest
    ):
        raise ReleaseError(
            f"Edition tag {tag} already exists with different composition; "
            "increment the Edition version"
        )

    archive = asset_path(output, edition["archive"])
    previous_archive = download_existing_asset(
        tag, Path(edition["archive"]).name, temporary_root
    )
    if not edition_archive_contents_match(previous_archive, archive):
        raise ReleaseError(
            f"Edition tag {tag} already exists with different aggregate contents; "
            "increment the Edition version"
        )
    previous_checksums = download_existing_asset(
        tag, Path(edition["checksums"]).name, temporary_root
    )
    verify_checksum_file(previous_checksums, [previous_manifest, previous_archive])

    notes = asset_path(output, edition["notes"])
    if not existing_release_metadata_matches(tag, edition["title"], notes, root):
        raise ReleaseError(f"Edition tag {tag} already exists with different release metadata")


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
                _verify_existing_pack(tag, pack, output, temporary_root, root)
            else:
                pending_packs.append(pack)

        edition = plan["edition"]
        if remote_tag_exists(edition["tag"], root):
            _verify_existing_edition(
                edition["tag"], edition, output, temporary_root, root
            )
        else:
            pending_edition = True

    published = []
    for pack in pending_packs:
        assets = [
            asset_path(output, pack[field])
            for field in (
                "archive",
                "archive_checksum",
                "manifest",
                "checksums",
                "catalog_entry",
                "release_checksums",
            )
        ]
        publish_release(
            pack["tag"],
            pack["title"],
            pack["source_commit"],
            asset_path(output, pack["notes"]),
            assets,
            root,
        )
        published.append(pack["tag"])

    if pending_edition:
        edition = plan["edition"]
        assets = [
            asset_path(output, edition[field])
            for field in ("archive", "manifest", "checksums")
        ]
        publish_release(
            edition["tag"],
            edition["title"],
            plan["source_commit"],
            asset_path(output, edition["notes"]),
            assets,
            root,
        )
        published.append(edition["tag"])

    return {
        "published": published,
        "skipped_existing_identical": (
            len(plan.get("packs", []))
            + (0 if pending_edition else 1)
            - len(pending_packs)
        ),
    }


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
