#!/usr/bin/env python3
"""Prepare deterministic Edition and Pack release assets; does not publish them."""

from __future__ import annotations

import argparse
import hashlib
import json
import os
import re
import subprocess
import sys
import zipfile
from pathlib import Path

from scripts.notebooklm.publisher import PublicationError, build_pack

SEMVER = re.compile(r"^(0|[1-9][0-9]*)\.(0|[1-9][0-9]*)\.(0|[1-9][0-9]*)$")


def read_json(path: Path) -> dict:
    try:
        value = json.loads(path.read_text(encoding="utf-8"))
    except (OSError, json.JSONDecodeError) as exc:
        raise PublicationError(f"unable to read {path}: {exc}") from exc
    if not isinstance(value, dict):
        raise PublicationError(f"{path} must contain a JSON object")
    return value


def canonical_json(value: dict) -> bytes:
    return (json.dumps(value, ensure_ascii=False, sort_keys=True, indent=2) + "\n").encode("utf-8")


def sha256(path: Path) -> str:
    return hashlib.sha256(path.read_bytes()).hexdigest()


def pack_source_commit(root: Path, pack_id: str, fallback: str) -> str:
    result = subprocess.run(
        ["git", "log", "-1", "--format=%H", "--", f"notebooklm/packs/{pack_id}"],
        cwd=root,
        check=False,
        capture_output=True,
        text=True,
    )
    candidate = result.stdout.strip()
    if result.returncode != 0 or not re.fullmatch(r"[0-9a-f]{40,64}", candidate):
        return fallback
    return candidate


def write_deterministic_zip(files: list[tuple[Path, str]], destination: Path) -> None:
    with zipfile.ZipFile(destination, "w", compression=zipfile.ZIP_DEFLATED, compresslevel=9) as archive:
        for path, name in sorted(files, key=lambda item: item[1]):
            info = zipfile.ZipInfo(name, date_time=(1980, 1, 1, 0, 0, 0))
            info.compress_type = zipfile.ZIP_DEFLATED
            info.create_system = 3
            info.external_attr = 0o100644 << 16
            info.flag_bits = 0
            archive.writestr(info, path.read_bytes(), compress_type=zipfile.ZIP_DEFLATED, compresslevel=9)


def prepare_release(root: Path, output: Path, source_commit: str, repository: str = "mojtaba-arvin/open-ielts-strategy") -> dict:
    root = Path(root).resolve()
    output = Path(output).resolve()
    if not re.fullmatch(r"[0-9a-f]{40,64}", source_commit):
        raise PublicationError("source_commit must be a full lowercase Git SHA")
    if not re.fullmatch(r"[A-Za-z0-9_.-]+/[A-Za-z0-9_.-]+", repository):
        raise PublicationError("repository must be owner/name")
    if output.exists():
        raise PublicationError("refusing to reuse an existing release output directory")

    edition = read_json(root / "notebooklm" / "edition.json")
    if edition.get("schema_version") != 1:
        raise PublicationError("unsupported Edition schema_version")
    edition_id = edition.get("edition_id")
    edition_version = edition.get("version")
    pack_ids = edition.get("packs")
    if not isinstance(edition_id, str) or not edition_id.strip():
        raise PublicationError("edition_id must be non-empty text")
    if not isinstance(edition_version, str) or not SEMVER.fullmatch(edition_version):
        raise PublicationError("Edition version must be canonical SemVer")
    edition_release_notes = edition.get("release_notes")
    if not isinstance(edition_release_notes, str) or not edition_release_notes.strip():
        raise PublicationError("Edition release_notes must be non-empty text")
    if not isinstance(pack_ids, list) or not pack_ids or any(not isinstance(item, str) for item in pack_ids):
        raise PublicationError("Edition must register at least one Pack")
    if len(set(pack_ids)) != len(pack_ids):
        raise PublicationError("Edition Pack IDs must be unique")
    pack_root = root / "notebooklm" / "packs"
    if pack_root.is_symlink() or not pack_root.is_dir():
        raise PublicationError("notebooklm/packs must be a regular directory")
    discovered = {item.name for item in pack_root.iterdir() if item.is_dir() and (item / "pack.json").is_file()}
    if discovered != set(pack_ids):
        raise PublicationError("Edition Pack registry must exactly match directories containing pack.json")

    output.mkdir(parents=True)
    pack_plans = []
    edition_pack_records = []
    release_assets = []

    for pack_id in sorted(pack_ids):
        pack_metadata = read_json(root / "notebooklm" / "packs" / pack_id / "pack.json")
        pack_release_notes = pack_metadata.get("release_notes")
        if not isinstance(pack_release_notes, str) or not pack_release_notes.strip():
            raise PublicationError(f"{pack_id}: pack release_notes must be non-empty text")
        pack_commit = pack_source_commit(root, pack_id, source_commit)
        result = build_pack(root, pack_id, output, pack_commit)
        pack_dir = Path(result["directory"])
        archive = Path(result["archive"])
        manifest = pack_dir / "manifest.json"
        checksums = pack_dir / "checksums.sha256"
        pack_tag = f"notebooklm-{pack_id}-v{result['version']}"
        release_url = f"https://github.com/{repository}/releases/tag/{pack_tag}"
        download_base = f"https://github.com/{repository}/releases/download/{pack_tag}"
        archive_checksum = output / f"{pack_id}-archive.sha256"
        archive_checksum.write_text(f"{sha256(archive)}  {archive.name}\\n", encoding="utf-8")
        catalog_entry = {
            "schema_version": 1,
            "id": pack_id,
            "title": pack_metadata["title"],
            "description": pack_metadata["description"],
            "language": pack_metadata["language"],
            "status": "released",
            "version": result["version"],
            "source_count": result["source_count"],
            "release_tag": pack_tag,
            "release_url": release_url,
            "asset_url": f"{download_base}/{archive.name}",
            "checksum_url": f"{download_base}/{archive_checksum.name}",
            "compatibility_status": "not_tested",
        }
        catalog_entry_path = pack_dir / "catalog-entry.json"
        catalog_entry_path.write_bytes(canonical_json(catalog_entry))
        pack_release_checksums = output / f"{pack_id}-release-checksums.sha256"
        pack_release_checksums.write_text("\\n".join([
            f"{sha256(archive)}  {archive.name}",
            f"{sha256(archive_checksum)}  {archive_checksum.name}",
            f"{sha256(manifest)}  {manifest.name}",
            f"{sha256(checksums)}  {checksums.name}",
            f"{sha256(catalog_entry_path)}  {catalog_entry_path.name}",
        ]) + "\\n", encoding="utf-8")
        pack_title = f"notebooklm: {pack_id} v{result['version']}"
        notes = output / f"release-notes-{pack_id}.md"
        notes.write_text(
            f"# {pack_title}\n\n"
            f"- Edition: {edition_id} v{edition_version}\n"
            f"- Pack: {pack_id} v{result['version']}\n"
            f"- Pack source commit: {pack_commit}\n"
            f"- Sources: {result['source_count']}\n"
            f"- Words: {result['total_word_count']}\n\n"
            f"{pack_release_notes.strip()}\n\n"
            "See the attached manifest and checksums for the exact source inventory. "
            "NotebookLM compatibility is claimed only when a separate manual acceptance report passes for this exact Pack version.\n",
            encoding="utf-8",
        )
        pack_plans.append({
            "id": pack_id,
            "version": result["version"],
            "tag": pack_tag,
            "title": pack_title,
            "source_commit": pack_commit,
            "archive": archive.name,
            "archive_checksum": archive_checksum.name,
            "catalog_entry": catalog_entry_path.relative_to(output).as_posix(),
            "release_checksums": pack_release_checksums.name,
            "manifest": manifest.relative_to(output).as_posix(),
            "checksums": checksums.relative_to(output).as_posix(),
            "notes": notes.name,
        })
        edition_pack_records.append({
            "id": pack_id,
            "version": result["version"],
            "tag": pack_tag,
            "source_commit": pack_commit,
            "source_count": result["source_count"],
            "total_word_count": result["total_word_count"],
            "manifest_sha256": sha256(manifest),
            "archive": archive.name,
            "archive_sha256": sha256(archive),
        })
        release_assets.extend([
            (archive, archive.name),
            (manifest, f"{pack_id}-manifest.json"),
            (checksums, f"{pack_id}-checksums.sha256"),
        ])

    edition_manifest = {
        "format": "notebooklm-learning-edition",
        "schema_version": 1,
        "edition": {"id": edition_id, "version": edition_version},
        "release_notes_sha256": hashlib.sha256(edition_release_notes.strip().encode("utf-8")).hexdigest(),
        "source_commit": source_commit,
        "packs": edition_pack_records,
    }
    edition_manifest_path = output / "edition-manifest.json"
    edition_manifest_path.write_bytes(canonical_json(edition_manifest))

    edition_archive = output / f"notebooklm-v{edition_version}.zip"
    edition_files = [(edition_manifest_path, "edition-manifest.json")]
    for item in pack_plans:
        edition_files.append((output / item["archive"], f"packs/{item['archive']}"))
    write_deterministic_zip(edition_files, edition_archive)

    checksummed = [
        f"{sha256(edition_manifest_path)}  edition-manifest.json",
        f"{sha256(edition_archive)}  {edition_archive.name}",
    ]
    release_checksums = output / "release-checksums.sha256"
    release_checksums.write_text("\n".join(checksummed) + "\n", encoding="utf-8")

    edition_tag = f"notebooklm-v{edition_version}"
    edition_title = f"notebooklm learning edition v{edition_version}"
    edition_notes = output / "release-notes-edition.md"
    edition_notes.write_text(
        f"# {edition_title}\n\n"
        f"- Edition: {edition_id} v{edition_version}\n"
        f"- Source commit: {source_commit}\n"
        f"- Packs: {len(edition_pack_records)}\n\n"
        f"{edition_release_notes.strip()}\n\n"
        "This is an immutable snapshot of the listed Pack versions. Individual Packs are also released independently. "
        "See edition-manifest.json and release-checksums.sha256 for inventory and integrity. "
        "NotebookLM compatibility is asserted only for Pack versions with a passing manual acceptance report.\n",
        encoding="utf-8",
    )

    plan = {
        "schema_version": 1,
        "source_commit": source_commit,
        "edition": {
            "id": edition_id,
            "version": edition_version,
            "tag": edition_tag,
            "title": edition_title,
            "archive": edition_archive.name,
            "manifest": edition_manifest_path.name,
            "checksums": release_checksums.name,
            "notes": edition_notes.name,
        },
        "packs": pack_plans,
    }
    plan_path = output / "release-plan.json"
    plan_path.write_bytes(canonical_json(plan))
    return plan


def main(argv=None) -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--root", type=Path, default=Path(__file__).resolve().parents[2])
    parser.add_argument("--output", type=Path, required=True)
    parser.add_argument("--source-commit", required=True)
    parser.add_argument("--repository", default=os.environ.get("GITHUB_REPOSITORY", "mojtaba-arvin/open-ielts-strategy"))
    args = parser.parse_args(argv)
    try:
        plan = prepare_release(args.root, args.output, args.source_commit, args.repository)
    except (PublicationError, OSError, subprocess.SubprocessError) as exc:
        print(f"NOTEBOOKLM RELEASE PREPARATION BLOCKED: {exc}", file=sys.stderr)
        return 1
    print(json.dumps({"edition": plan["edition"], "packs": plan["packs"]}, sort_keys=True))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
