#!/usr/bin/env python3
"""Build a deterministic NotebookLM Pack from MIT-licensed project-authored Markdown sources."""

from __future__ import annotations

import argparse
import hashlib
import json
import re
import sys
import zipfile
from datetime import datetime, timezone
from pathlib import Path
from pathlib import PurePosixPath
from urllib.parse import urlsplit

PUBLISHER_VERSION = "0.1.0"
MAX_SOURCE_WORDS = 500_000
SEMVER = re.compile(r"^(0|[1-9][0-9]*)\.(0|[1-9][0-9]*)\.(0|[1-9][0-9]*)$")
PACK_ID = re.compile(r"^[a-z0-9]+(?:-[a-z0-9]+)*$")
SOURCE_ID = re.compile(r"^[a-z0-9][a-z0-9.-]*$")
SECRET_PATTERNS = (
    re.compile(r"-----BEGIN (?:RSA |EC |OPENSSH )?PRIVATE KEY-----"),
    re.compile(r"\bgh[pousr]_[A-Za-z0-9]{20,}\b"),
    re.compile(r"\bgithub_pat_[A-Za-z0-9_]{20,}\b"),
    re.compile(r"\bAIza[0-9A-Za-z_-]{20,}\b"),
    re.compile(r"\bsk-[A-Za-z0-9]{20,}\b"),
)


class PublicationError(ValueError):
    """Raised when a Pack cannot be safely and reproducibly published."""


def _load_json(path: Path) -> dict:
    try:
        value = json.loads(path.read_text(encoding="utf-8"))
    except (OSError, UnicodeError, json.JSONDecodeError) as exc:
        raise PublicationError(f"unable to read JSON file {path}: {exc}") from exc
    if not isinstance(value, dict):
        raise PublicationError(f"{path} must contain a JSON object")
    return value


def _require_text(value, field: str) -> str:
    if not isinstance(value, str) or not value.strip():
        raise PublicationError(f"{field} must be non-empty text")
    return value.strip()


def _validate_evidence_ref(value, source_id: str) -> str:
    reference = _require_text(value, "rights.evidence_ref")
    if reference == "project-license:MIT" or re.fullmatch(r"rights-record:[A-Za-z0-9][A-Za-z0-9._:-]*", reference):
        return reference
    try:
        parsed = urlsplit(reference)
    except ValueError as exc:
        raise PublicationError(f"{source_id}: rights.evidence_ref is not a valid public reference") from exc
    if parsed.scheme == "https" and parsed.netloc and not parsed.username and not parsed.password and not parsed.query and not parsed.fragment:
        return reference
    raise PublicationError(
        f"{source_id}: rights.evidence_ref must be an opaque rights-record ID or a public HTTPS URL without query/fragment data"
    )


def _validate_semver(value, field: str) -> str:
    value = _require_text(value, field)
    if not SEMVER.fullmatch(value):
        raise PublicationError(f"{field} must be canonical SemVer MAJOR.MINOR.PATCH")
    return value


def _parse_timestamp(value, field: str) -> str:
    value = _require_text(value, field)
    try:
        parsed = datetime.fromisoformat(value.replace("Z", "+00:00"))
    except ValueError as exc:
        raise PublicationError(f"{field} must be an ISO 8601 timestamp") from exc
    if parsed.tzinfo is None or parsed.utcoffset() is None:
        raise PublicationError(f"{field} must include a timezone")
    return value


def _sha256(data: bytes) -> str:
    return hashlib.sha256(data).hexdigest()


def _safe_file(base: Path, relative: str, field: str) -> tuple[Path, str]:
    relative = _require_text(relative, field)
    if "\\" in relative:
        raise PublicationError(f"{field} must use POSIX relative paths")
    pure = PurePosixPath(relative)
    if pure.is_absolute() or not pure.parts or any(part in {"", ".", ".."} for part in pure.parts):
        raise PublicationError(f"{field} contains an unsafe path")
    candidate = base
    for part in pure.parts:
        candidate = candidate / part
        if candidate.is_symlink():
            raise PublicationError(f"{field} must not traverse symlinks")
    try:
        resolved = candidate.resolve(strict=True)
        resolved.relative_to(base.resolve(strict=True))
    except (OSError, ValueError) as exc:
        raise PublicationError(f"{field} is missing or escapes its allowed directory") from exc
    if not resolved.is_file():
        raise PublicationError(f"{field} must reference a regular file")
    return resolved, pure.as_posix()


def _is_project_derived(derived_from: list, root: Path, source_id: str) -> bool:
    """Return true only when every derived source resolves to a real repository file."""
    if not all(isinstance(item, str) and item.startswith("project:") for item in derived_from):
        return False
    root_resolved = root.resolve(strict=True)
    for reference in derived_from:
        relative = PurePosixPath(reference.removeprefix("project:"))
        if not relative.parts or relative.is_absolute() or ".." in relative.parts:
            raise PublicationError(f"{source_id}: unsafe project-derived source reference")
        candidate = root.joinpath(*relative.parts)
        if candidate.is_symlink():
            raise PublicationError(f"{source_id}: project-derived source must not be a symlink")
        try:
            resolved = candidate.resolve(strict=True)
            resolved.relative_to(root_resolved)
        except (OSError, ValueError) as exc:
            raise PublicationError(f"{source_id}: project-derived source does not exist inside the repository") from exc
        if not resolved.is_file():
            raise PublicationError(f"{source_id}: project-derived source must be a regular file")
    return True


def _validate_rights(source: dict, digest: str, edition_id: str, pack_id: str, root: Path) -> dict:
    """Validate project-owned MIT content without inventing external approval gates.

    Original content and derivatives whose complete source set resolves to
    repository files are covered by the repository-wide MIT license. Third-party,
    user-supplied, public-domain, and externally derived content retain
    source-specific evidence and review requirements.
    """
    source_id = source.get("source_id", "source")
    origin = source.get("content_origin")
    rights = source.get("rights")
    if not isinstance(rights, dict):
        raise PublicationError(f"{source_id}: rights record is required")
    derived_from = source.get("derived_from")
    if origin == "derived":
        if not isinstance(derived_from, list) or not derived_from or any(not isinstance(item, str) or not item.strip() for item in derived_from):
            raise PublicationError(f"{source_id}: derived_from must list source references")
        project_derived = _is_project_derived(derived_from, root, source_id)
    else:
        project_derived = False
    first_party_project = origin == "original" or project_derived
    expected_status = "covered_by_project_license" if first_party_project else "approved"
    if rights.get("publication_status") != expected_status:
        raise PublicationError(
            f"{source_id}: publication_status must be {expected_status} for this content origin"
        )
    operations = rights.get("permitted_operations")
    if not isinstance(operations, list) or any(not isinstance(item, str) for item in operations):
        raise PublicationError(f"{source_id}: permitted_operations must be a list of strings")
    if origin == "derived":
        if "transform_or_adapt" not in operations or "redistribute_derived_content" not in operations:
            raise PublicationError(f"{source_id}: derived content requires adaptation and derived-redistribution permission")
    elif "redistribute_source" not in operations:
        raise PublicationError(f"{source_id}: redistribute_source permission is required")

    _require_text(rights.get("rights_holder"), "rights.rights_holder")
    license_expression = _require_text(rights.get("license_expression"), "rights.license_expression")
    evidence_ref = _validate_evidence_ref(rights.get("evidence_ref"), source_id)
    if rights.get("content_digest") != digest:
        raise PublicationError(f"{source_id}: rights content_digest does not match source bytes")

    if first_party_project:
        if license_expression != "MIT" or evidence_ref != "project-license:MIT":
            raise PublicationError(f"{source_id}: project-owned content must use the repository MIT license")
        required_project_operations = (
            {"transform_or_adapt", "redistribute_derived_content"}
            if origin == "derived"
            else {"redistribute_source"}
        )
        if not required_project_operations.issubset(set(operations)):
            raise PublicationError(f"{source_id}: MIT project license does not cover the required redistribution operations")
    else:
        if evidence_ref == "project-license:MIT":
            raise PublicationError(f"{source_id}: the first-party project license cannot authorize third-party or user-supplied content")
        _require_text(rights.get("reviewer"), "rights.reviewer")
        _parse_timestamp(rights.get("reviewed_at"), "rights.reviewed_at")

    scope = rights.get("scope")
    if not isinstance(scope, dict):
        raise PublicationError(f"{source_id}: explicit rights scope is required")
    if scope.get("content_digest") != digest:
        raise PublicationError(f"{source_id}: rights scope digest does not match source bytes")
    if scope.get("edition_id") != edition_id:
        raise PublicationError(f"{source_id}: rights scope does not include this Edition")
    pack_ids = scope.get("pack_ids")
    if not isinstance(pack_ids, list) or any(not isinstance(item, str) for item in pack_ids) or pack_id not in pack_ids:
        raise PublicationError(f"{source_id}: rights scope does not include this Pack")
    formats = scope.get("formats")
    if not isinstance(formats, list) or any(not isinstance(item, str) for item in formats) or not {"markdown", "zip"}.issubset(set(formats)):
        raise PublicationError(f"{source_id}: rights scope must permit Markdown and ZIP distribution")
    territories = scope.get("territories")
    if not isinstance(territories, list) or any(not isinstance(item, str) for item in territories) or "worldwide" not in territories:
        raise PublicationError(f"{source_id}: rights scope must permit worldwide distribution")
    audiences = scope.get("audiences")
    if not isinstance(audiences, list) or any(not isinstance(item, str) for item in audiences) or "public" not in audiences:
        raise PublicationError(f"{source_id}: rights scope must permit public distribution")
    scoped_operations = scope.get("permitted_operations")
    required_operations = {"transform_or_adapt", "redistribute_derived_content"} if origin == "derived" else {"redistribute_source"}
    if not isinstance(scoped_operations, list) or any(not isinstance(item, str) for item in scoped_operations) or not required_operations.issubset(set(scoped_operations)):
        raise PublicationError(f"{source_id}: rights scope does not cover the required operations")
    if not set(scoped_operations).issubset(set(operations)):
        raise PublicationError(f"{source_id}: rights scope exceeds the permitted operations")
    valid_from = _parse_timestamp(scope.get("valid_from"), "rights.scope.valid_from")
    valid_from_dt = datetime.fromisoformat(valid_from.replace("Z", "+00:00"))
    now = datetime.now(timezone.utc)
    if valid_from_dt > now:
        raise PublicationError(f"{source_id}: rights scope is not yet effective")
    if "expires_at" not in scope:
        raise PublicationError(f"{source_id}: rights scope must explicitly declare expires_at or null")
    expires_at = scope.get("expires_at")
    if expires_at is not None:
        expires_at = _parse_timestamp(expires_at, "rights.scope.expires_at")
        expires_dt = datetime.fromisoformat(expires_at.replace("Z", "+00:00"))
        if expires_dt <= now:
            raise PublicationError(f"{source_id}: rights scope has expired")

    if first_party_project:
        # Source quality is checked through authored structure, deterministic validation,
        # synthetic regression tests, and CI. A separate legal/educational/privacy/
        # publication sign-off is not a prerequisite for content authored by the project.
        return rights

    content_review = source.get("content_review")
    if not isinstance(content_review, dict) or content_review.get("status") != "approved":
        raise PublicationError(f"{source_id}: educational content review is not approved")
    _require_text(content_review.get("reviewer"), "content_review.reviewer")
    _parse_timestamp(content_review.get("reviewed_at"), "content_review.reviewed_at")
    if content_review.get("content_digest") != digest:
        raise PublicationError(f"{source_id}: educational review digest does not match source bytes")

    privacy_review = source.get("privacy_review")
    if not isinstance(privacy_review, dict) or privacy_review.get("status") != "approved":
        raise PublicationError(f"{source_id}: privacy review is not approved")
    _require_text(privacy_review.get("reviewer"), "privacy_review.reviewer")
    _parse_timestamp(privacy_review.get("reviewed_at"), "privacy_review.reviewed_at")
    if privacy_review.get("content_digest") != digest:
        raise PublicationError(f"{source_id}: privacy review digest does not match source bytes")

    publication = source.get("publication_approval")
    if not isinstance(publication, dict) or publication.get("status") != "approved":
        raise PublicationError(f"{source_id}: explicit publication approval is required")
    _require_text(publication.get("reviewer"), "publication_approval.reviewer")
    _parse_timestamp(publication.get("reviewed_at"), "publication_approval.reviewed_at")
    if publication.get("content_digest") != digest:
        raise PublicationError(f"{source_id}: publication approval digest does not match source bytes")
    return rights

def _canonical_json(value: dict) -> bytes:
    return (json.dumps(value, ensure_ascii=False, sort_keys=True, indent=2) + "\n").encode("utf-8")


PRIVATE_DATA_MARKERS = (
    re.compile(r"\b(?:PRIVATE_LEARNER_DATA|STUDENT_SUBMISSION|PRIVATE_TRANSCRIPT|PRIVATE_CHAT_LOG)\b", re.IGNORECASE),
)

def _word_count(text: str) -> int:
    return len(re.findall(r"\b[\w'-]+\b", text, flags=re.UNICODE))


def _zip_tree(source_dir: Path, zip_path: Path) -> None:
    with zipfile.ZipFile(zip_path, "w", compression=zipfile.ZIP_DEFLATED, compresslevel=9) as archive:
        for path in sorted(item for item in source_dir.rglob("*") if item.is_file()):
            relative = path.relative_to(source_dir).as_posix()
            info = zipfile.ZipInfo(relative, date_time=(1980, 1, 1, 0, 0, 0))
            info.compress_type = zipfile.ZIP_DEFLATED
            info.create_system = 3
            info.external_attr = 0o100644 << 16
            info.flag_bits = 0
            archive.writestr(info, path.read_bytes(), compress_type=zipfile.ZIP_DEFLATED, compresslevel=9)


def build_pack(root: Path, pack_id: str, output_root: Path, source_commit: str) -> dict:
    """Validate and build one Pack. Existing output paths are never overwritten."""
    root = Path(root).resolve()
    output_root = Path(output_root).resolve()
    if not PACK_ID.fullmatch(pack_id):
        raise PublicationError("pack_id must be lowercase kebab-case")
    if not re.fullmatch(r"[0-9a-f]{40,64}", source_commit):
        raise PublicationError("source_commit must be a full lowercase Git SHA")

    edition_path = root / "notebooklm" / "edition.json"
    pack_root = root / "notebooklm" / "packs"
    pack_dir = pack_root / pack_id
    if edition_path.is_symlink() or pack_root.is_symlink() or pack_dir.is_symlink():
        raise PublicationError("Edition and Pack roots must not be symlinks")
    try:
        pack_dir.resolve(strict=True).relative_to(pack_root.resolve(strict=True))
    except (OSError, ValueError) as exc:
        raise PublicationError("Pack directory is missing or escapes the Pack root") from exc
    pack_file = pack_dir / "pack.json"
    if pack_file.is_symlink():
        raise PublicationError("Pack definition must not be a symlink")
    edition = _load_json(edition_path)
    pack = _load_json(pack_file)

    if edition.get("schema_version") != 1:
        raise PublicationError("unsupported Edition schema_version")
    edition_id = _require_text(edition.get("edition_id"), "edition_id")
    edition_version = _validate_semver(edition.get("version"), "edition.version")
    _require_text(edition.get("release_notes"), "edition.release_notes")
    edition_packs = edition.get("packs")
    if not isinstance(edition_packs, list) or pack_id not in edition_packs:
        raise PublicationError(f"Pack {pack_id} is not registered in the Edition")

    if pack.get("schema_version") != 1:
        raise PublicationError("unsupported Pack schema_version")
    if pack.get("edition_id") != edition_id or pack.get("pack_id") != pack_id:
        raise PublicationError("Pack identity does not match the Edition and requested Pack")
    pack_version = _validate_semver(pack.get("version"), "pack.version")
    title = _require_text(pack.get("title"), "pack.title")
    description = _require_text(pack.get("description"), "pack.description")
    language = _require_text(pack.get("language"), "pack.language")
    _require_text(pack.get("release_notes"), "pack.release_notes")
    metadata_paths = pack.get("sources")
    if not isinstance(metadata_paths, list) or not metadata_paths or any(not isinstance(item, str) for item in metadata_paths):
        raise PublicationError("Pack sources must be a non-empty list of metadata paths")
    if len(set(metadata_paths)) != len(metadata_paths):
        raise PublicationError("Pack metadata paths must be unique")
    allowed_entries = {"pack.json", "metadata", "sources"}
    unexpected_entries = {item.name for item in pack_dir.iterdir()} - allowed_entries
    if unexpected_entries:
        raise PublicationError(f"Pack contains unmanifested top-level entries: {', '.join(sorted(unexpected_entries))}")
    metadata_root = pack_dir / "metadata"
    source_root = pack_dir / "sources"
    if metadata_root.is_symlink() or source_root.is_symlink() or not metadata_root.is_dir() or not source_root.is_dir():
        raise PublicationError("Pack metadata/ and sources/ must be regular directories")
    actual_metadata_paths = set()
    for item in metadata_root.rglob("*"):
        if item.is_symlink():
            raise PublicationError("Pack metadata tree must not contain symlinks")
        if item.is_file():
            if item.suffix.lower() != ".json":
                raise PublicationError("Pack metadata tree may contain only JSON files")
            actual_metadata_paths.add(item.relative_to(pack_dir).as_posix())
    if actual_metadata_paths != set(metadata_paths):
        raise PublicationError("Pack metadata inventory contains unmanifested or missing files")
    for item in source_root.rglob("*"):
        if item.is_symlink():
            raise PublicationError("Pack source tree must not contain symlinks")
        if item.is_file() and item.suffix.lower() != ".md":
            raise PublicationError("Pack source tree may contain only Markdown files")

    budget = pack.get("source_budget", {})
    if not isinstance(budget, dict):
        raise PublicationError("source_budget must be an object")
    max_sources = budget.get("max_sources", 40)
    max_words = budget.get("max_total_words", 100000)
    max_source_bytes = budget.get("max_source_bytes", 10 * 1024 * 1024)
    max_total_bytes = budget.get("max_total_bytes", 50 * 1024 * 1024)
    if type(max_sources) is not int or not 1 <= max_sources <= 100:
        raise PublicationError("source_budget.max_sources must be an integer from 1 to 100")
    if type(max_words) is not int or max_words < 1:
        raise PublicationError("source_budget.max_total_words must be a positive integer")
    if type(max_source_bytes) is not int or not 1 <= max_source_bytes <= 200 * 1024 * 1024:
        raise PublicationError("source_budget.max_source_bytes must be from 1 byte to 200 MiB")
    if type(max_total_bytes) is not int or max_total_bytes < 1:
        raise PublicationError("source_budget.max_total_bytes must be a positive integer")
    if len(metadata_paths) > max_sources:
        raise PublicationError("Pack exceeds its declared source-count budget")

    records = []
    seen_ids = set()
    seen_paths = set()
    total_words = 0
    total_bytes = 0

    for index, metadata_path in enumerate(metadata_paths):
        if not isinstance(metadata_path, str) or not metadata_path.startswith("metadata/") or not metadata_path.endswith(".json"):
            raise PublicationError(f"sources[{index}] must reference a JSON file under metadata/")
        metadata_file, metadata_relative = _safe_file(pack_dir, metadata_path, f"sources[{index}] metadata path")
        source = _load_json(metadata_file)
        if source.get("schema_version") != 1:
            raise PublicationError(f"{metadata_relative}: unsupported source metadata schema")
        source_id = _require_text(source.get("source_id"), f"{metadata_relative}.source_id")
        if not SOURCE_ID.fullmatch(source_id):
            raise PublicationError(f"{metadata_relative}: source_id is not canonical")
        if source_id in seen_ids:
            raise PublicationError(f"duplicate source_id: {source_id}")
        seen_ids.add(source_id)
        source_title = _require_text(source.get("title"), f"{source_id}.title")
        source_language = _require_text(source.get("language", language), f"{source_id}.language")
        origin = _require_text(source.get("content_origin"), f"{source_id}.content_origin")
        if origin not in {"original", "third_party", "public_domain", "user_supplied", "derived"}:
            raise PublicationError(f"{source_id}: invalid content_origin")
        derived_from = source.get("derived_from", [])
        related_sources = source.get("related_sources", [])
        if not isinstance(derived_from, list) or any(not isinstance(item, str) or not item.strip() for item in derived_from):
            raise PublicationError(f"{source_id}: derived_from must be a list of source references")
        if not isinstance(related_sources, list) or any(not isinstance(item, str) or not item.strip() for item in related_sources):
            raise PublicationError(f"{source_id}: related_sources must be a list of source IDs")
        rights = source.get("rights")
        if not isinstance(rights, dict):
            raise PublicationError(f"{source_id}: rights record is required")
        license_expression = _require_text(rights.get("license_expression"), f"{source_id}.license_expression")

        content_file, content_relative = _safe_file(pack_dir, source.get("path"), f"{source_id}.path")
        if not content_relative.startswith("sources/") or not content_relative.lower().endswith(".md"):
            raise PublicationError(f"{source_id}: source path must be a Markdown file under sources/")
        if content_relative in seen_paths:
            raise PublicationError(f"duplicate source path: {content_relative}")
        seen_paths.add(content_relative)
        raw = content_file.read_bytes()
        if len(raw) > max_source_bytes:
            raise PublicationError(f"{source_id}: source exceeds its configured byte budget")
        try:
            text = raw.decode("utf-8")
        except UnicodeDecodeError as exc:
            raise PublicationError(f"{source_id}: source must be valid UTF-8") from exc
        if not text.strip():
            raise PublicationError(f"{source_id}: source content is empty")
        for pattern in SECRET_PATTERNS:
            if pattern.search(text):
                raise PublicationError(f"{source_id}: possible credential/private-key material detected")
        for pattern in PRIVATE_DATA_MARKERS:
            if pattern.search(text):
                raise PublicationError(f"{source_id}: explicit private learner data marker detected")

        digest = _sha256(raw)
        rights = _validate_rights(source, digest, edition_id, pack_id, root)
        words = _word_count(text)
        if words < 1:
            raise PublicationError(f"{source_id}: source must contain at least one word")
        if words > MAX_SOURCE_WORDS:
            raise PublicationError(f"{source_id}: exceeds the 500,000-word source ceiling")
        total_words += words
        total_bytes += len(raw)
        records.append({
            "source_id": source_id,
            "title": source_title,
            "path": content_relative,
            "sha256": digest,
            "size_bytes": len(raw),
            "word_count": words,
            "language": source_language,
            "content_origin": origin,
            "derived_from": sorted(derived_from),
            "related_source_ids": sorted(related_sources),
            "license_expression": license_expression,
            "rights_evidence_ref": rights["evidence_ref"],
            "rights_status": rights["publication_status"],
            "rights_scope": {
                "content_digest": rights["scope"]["content_digest"],
                "edition_id": rights["scope"]["edition_id"],
                "pack_ids": sorted(rights["scope"]["pack_ids"]),
                "formats": sorted(rights["scope"]["formats"]),
                "territories": sorted(rights["scope"]["territories"]),
                "audiences": sorted(rights["scope"]["audiences"]),
                "permitted_operations": sorted(rights["scope"]["permitted_operations"]),
                "valid_from": rights["scope"]["valid_from"],
                "expires_at": rights["scope"]["expires_at"],
            },
            "educational_review_status": source.get("content_review", {}).get("status", "not_required_first_party"),
            "privacy_review_status": source.get("privacy_review", {}).get("status", "automated_checks_only"),
            "publication_approval_status": source.get("publication_approval", {}).get("status", "covered_by_project_license"),
        })

    if seen_paths != {
        item.relative_to(pack_dir).as_posix()
        for item in source_root.rglob("*")
        if item.is_file()
    }:
        raise PublicationError("Pack source inventory contains unmanifested or missing files")
    for record in records:
        missing_references = set(record["related_source_ids"]) - seen_ids
        if missing_references:
            raise PublicationError(f"{record['source_id']}: missing related source references: {', '.join(sorted(missing_references))}")
    if total_words > max_words:
        raise PublicationError("Pack exceeds its declared total-word budget")
    if total_bytes > max_total_bytes:
        raise PublicationError("Pack exceeds its declared total-byte budget")

    destination = output_root / f"{pack_id}-v{pack_version}"
    archive_path = output_root / f"{pack_id}-v{pack_version}.zip"
    if destination.exists() or archive_path.exists():
        raise PublicationError("refusing to overwrite an existing Pack build or ZIP")
    output_root.mkdir(parents=True, exist_ok=True)
    destination.mkdir(parents=False, exist_ok=False)

    for record in records:
        source_path = pack_dir / record["path"]
        target = destination / record["path"]
        target.parent.mkdir(parents=True, exist_ok=True)
        target.write_bytes(source_path.read_bytes())

    manifest = {
        "format": "notebooklm-learning-pack",
        "schema_version": 1,
        "edition": {"id": edition_id},
        "pack": {
            "id": pack_id,
            "version": pack_version,
            "title": title,
            "description": description,
            "language": language,
        },
        "source_commit": source_commit,
        "publisher_version": PUBLISHER_VERSION,
        "source_count": len(records),
        "total_size_bytes": total_bytes,
        "total_word_count": total_words,
        "source_budget": {
            "max_sources": max_sources,
            "max_total_words": max_words,
            "max_source_bytes": max_source_bytes,
            "max_total_bytes": max_total_bytes,
        },
        "sources": sorted(records, key=lambda item: item["source_id"]),
    }
    manifest_bytes = _canonical_json(manifest)
    (destination / "manifest.json").write_bytes(manifest_bytes)

    checksummed = []
    for path in sorted(item for item in destination.rglob("*") if item.is_file()):
        relative = path.relative_to(destination).as_posix()
        checksummed.append(f"{_sha256(path.read_bytes())}  {relative}")
    (destination / "checksums.sha256").write_text("\n".join(checksummed) + "\n", encoding="utf-8")

    _zip_tree(destination, archive_path)
    return {
        "pack_id": pack_id,
        "version": pack_version,
        "directory": str(destination),
        "archive": str(archive_path),
        "source_count": len(records),
        "total_word_count": total_words,
        "manifest_sha256": _sha256(manifest_bytes),
    }


def main(argv=None) -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--root", type=Path, default=Path(__file__).resolve().parents[2])
    parser.add_argument("--pack", required=True)
    parser.add_argument("--output", type=Path, required=True)
    parser.add_argument("--source-commit", required=True)
    args = parser.parse_args(argv)
    try:
        result = build_pack(args.root, args.pack, args.output, args.source_commit)
    except PublicationError as exc:
        print(f"NOTEBOOKLM BUILD BLOCKED: {exc}", file=sys.stderr)
        return 1
    print(json.dumps(result, sort_keys=True))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
