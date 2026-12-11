#!/usr/bin/env python3
"""Resumable, local-only extraction for a private transcript corpus."""
from __future__ import annotations

import argparse
from collections import Counter
import hashlib
import json
import os
from pathlib import Path
import re
import stat
import sys
from urllib.parse import urlparse

ROOT = Path(__file__).resolve().parents[1]
if str(ROOT) not in sys.path:
    sys.path.insert(0, str(ROOT))

from scripts.private_transcript_extract import (  # noqa: E402
    PROMPT_VERSION,
    _safe_exception_chain,
    build_private_result,
)

SOURCE_ID_RE = re.compile(r"(?:TR-\d{1,4}|YT-[A-Za-z0-9_-]{11})\Z")
SHA_RE = re.compile(r"[0-9a-f]{40}\Z")


def _outside_repository(path: Path, label: str) -> Path:
    resolved = path.expanduser().resolve()
    if resolved == ROOT or ROOT in resolved.parents:
        raise ValueError(f"{label} must be outside the public repository")
    return resolved


def _validate_local_endpoint(value: str) -> str:
    parsed = urlparse(value)
    if (
        parsed.scheme != "http"
        or parsed.hostname not in {"127.0.0.1", "localhost", "::1"}
        or parsed.username
        or parsed.password
        or parsed.query
        or parsed.fragment
    ):
        raise ValueError("model endpoint must be a loopback HTTP URL")
    return value


def _git_blob_sha(data: bytes) -> str:
    header = b"blob " + str(len(data)).encode("ascii") + b"\0"
    return hashlib.sha1(header + data).hexdigest()


def _prepare_private_directory(path: Path) -> Path:
    path.mkdir(mode=0o700, parents=True, exist_ok=True)
    if path.is_symlink() or not path.is_dir():
        raise ValueError("invalid output directory")
    try:
        path.chmod(0o700)
    except OSError:
        pass
    if stat.S_IMODE(path.stat().st_mode) & 0o077:
        raise ValueError("output directory permissions are too broad")
    return path.resolve()


def _load_progress(path: Path) -> dict:
    if path.is_symlink():
        raise ValueError("invalid progress file")
    if not path.exists():
        return {"schema_version": 1, "sources": {}}
    if not path.is_file():
        raise ValueError("invalid progress file")
    payload = json.loads(path.read_text(encoding="utf-8"))
    if payload.get("schema_version") != 1 or not isinstance(payload.get("sources"), dict):
        raise ValueError("unsupported progress file")
    try:
        path.chmod(0o600)
    except OSError:
        pass
    return payload


def _valid_existing_artifact(path: Path, source_id: str, blob_sha: str) -> bool:
    if path.is_symlink() or not path.is_file():
        return False
    payload = json.loads(path.read_text(encoding="utf-8"))
    return (
        payload.get("source_id") == source_id
        and payload.get("source_blob_sha") == blob_sha
        and payload.get("claim_eligible") is False
        and payload.get("publication_status") == "not_approved"
    )


def _save_progress(path: Path, payload: dict) -> None:
    temporary = path.with_name(path.name + ".tmp")
    if temporary.exists() or temporary.is_symlink():
        temporary.unlink()
    descriptor = os.open(temporary, os.O_WRONLY | os.O_CREAT | os.O_EXCL, 0o600)
    try:
        with os.fdopen(descriptor, "w", encoding="utf-8") as stream:
            json.dump(payload, stream, ensure_ascii=False, indent=2)
            stream.write("\n")
        os.replace(temporary, path)
        path.chmod(0o600)
    except Exception:
        try:
            temporary.unlink()
        except OSError:
            pass
        raise


def _write_private_json(path: Path, payload: dict) -> None:
    encoded = (json.dumps(payload, ensure_ascii=False, indent=2) + "\n").encode("utf-8")
    descriptor = os.open(path, os.O_WRONLY | os.O_CREAT | os.O_EXCL, 0o600)
    try:
        with os.fdopen(descriptor, "wb") as stream:
            stream.write(encoded)
    except Exception:
        try:
            path.unlink()
        except OSError:
            pass
        raise


def _manifest_records(manifest: dict, selected_ids: set[str] | None):
    records = manifest.get("records")
    if not isinstance(records, list):
        raise ValueError("manifest records are missing")
    pending = [
        record for record in records
        if isinstance(record, dict) and record.get("processing_status") == "pending"
    ]
    if selected_ids:
        pending = [record for record in pending if record.get("source_id") in selected_ids]
    counts = Counter(record.get("source_id") for record in pending)
    duplicates = {source_id for source_id, count in counts.items() if count > 1}
    return pending, duplicates


def _record_input(record: dict, source_root: Path) -> tuple[str, str, str]:
    source_id = record.get("source_id")
    if not isinstance(source_id, str) or not SOURCE_ID_RE.fullmatch(source_id):
        raise ValueError("invalid source identifier")
    identity_review = record.get("identity_review")
    if identity_review not in {"clear", "needs_review"}:
        raise ValueError("invalid identity review state")
    if identity_review == "needs_review" and not source_id.startswith("YT-"):
        raise ValueError("ambiguous identity must retain its video identifier")
    if source_id.startswith("YT-") and record.get("video_id") != source_id[3:]:
        raise ValueError("video identifier does not match the manifest source ID")

    paths = record.get("file_paths")
    shas = record.get("git_blob_shas")
    if not isinstance(paths, list) or len(paths) != 1:
        raise ValueError("record must map to exactly one source file")
    if not isinstance(shas, list) or len(shas) != 1:
        raise ValueError("record must contain exactly one source blob SHA")
    relative = Path(paths[0])
    expected_sha = shas[0]
    if relative.is_absolute() or ".." in relative.parts or relative.suffix.lower() != ".srt":
        raise ValueError("invalid source path")
    if not isinstance(expected_sha, str) or not SHA_RE.fullmatch(expected_sha):
        raise ValueError("invalid source blob SHA")

    source_path = (source_root / relative).resolve()
    if source_root not in source_path.parents or not source_path.is_file():
        raise ValueError("source file is outside the source directory or missing")
    data = source_path.read_bytes()
    actual_sha = _git_blob_sha(data)
    if actual_sha != expected_sha:
        raise ValueError("source blob SHA mismatch")
    transcript = data.decode("utf-8-sig")
    if not transcript.strip():
        raise ValueError("empty transcript")
    return source_id, identity_review, transcript


def main(argv=None, provider_factory=None) -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--source-dir", required=True, help="Local root of the private source files")
    parser.add_argument("--manifest", required=True, help="Local private JSON manifest")
    parser.add_argument("--output-dir", required=True, help="Private output directory outside this repository")
    parser.add_argument("--model", required=True, help="Local Ollama model name")
    parser.add_argument("--endpoint", default="http://127.0.0.1:11434/api/generate")
    parser.add_argument("--source-id", action="append", default=[], help="Optional source ID filter; repeatable")
    parser.add_argument("--limit", type=int, default=None, help="Optional maximum number of pending records")
    parser.add_argument("--dry-run", action="store_true", help="Validate the manifest selection without model calls")
    args = parser.parse_args(argv)

    try:
        endpoint = _validate_local_endpoint(args.endpoint)
        source_root = _outside_repository(Path(args.source_dir), "source directory")
        manifest_path = _outside_repository(Path(args.manifest), "private manifest")
        output_path = _outside_repository(Path(args.output_dir), "output directory")
        if not source_root.is_dir() or not manifest_path.is_file():
            raise ValueError("source directory or manifest is unavailable")
        if output_path == source_root or source_root in output_path.parents or output_path in source_root.parents:
            raise ValueError("output directory must be separate from the source directory")
        manifest = json.loads(manifest_path.read_text(encoding="utf-8"))
        selected_ids = set(args.source_id)
        pending, duplicate_ids = _manifest_records(manifest, selected_ids)
        if args.limit is not None:
            if args.limit < 1:
                raise ValueError("limit must be positive")
            pending = pending[:args.limit]
        identity_review_count = sum(r.get("identity_review") == "needs_review" for r in pending)
        if args.dry_run:
            valid = 0
            invalid = 0
            for record in pending:
                if record.get("source_id") in duplicate_ids:
                    continue
                try:
                    _record_input(record, source_root)
                    valid += 1
                except Exception:
                    invalid += 1
            print(json.dumps({
                "status": "dry_run",
                "selected_pending": len(pending),
                "valid_sources": valid,
                "invalid_sources": invalid,
                "duplicate_source_ids": len(duplicate_ids),
                "identity_review_sources": identity_review_count,
            }, sort_keys=True))
            return 0

        output_path = _prepare_private_directory(output_path)
        progress_path = output_path / "progress.json"
        progress = _load_progress(progress_path)
        sources = progress["sources"]
        eligible = 0
        processed = 0
        skipped = 0
        failed = 0
        if pending:
            if provider_factory is None:
                from open_ielts_strategy.provider_registry import build_extraction_provider
                factory = build_extraction_provider
            else:
                factory = provider_factory
            provider = factory("ollama", model=args.model, endpoint=endpoint)
        else:
            provider = None

        for record in pending:
            source_id = record.get("source_id")
            if source_id in duplicate_ids:
                skipped += 1
                continue
            try:
                source_id, identity_review, transcript = _record_input(record, source_root)
                blob_sha = record["git_blob_shas"][0]
                previous = sources.get(source_id, {})
                output_name = f"{source_id}--{blob_sha[:12]}.json"
                artifact_path = output_path / output_name
                eligible += 1
                if (
                    previous.get("blob_sha") == blob_sha
                    and previous.get("status") == "completed"
                    and _valid_existing_artifact(artifact_path, source_id, blob_sha)
                ):
                    skipped += 1
                    continue
                if artifact_path.exists() or artifact_path.is_symlink():
                    raise ValueError("private output already exists; refusing to overwrite")

                result = build_private_result(transcript, provider, args.model)
                result["source_id"] = source_id
                result["source_blob_sha"] = blob_sha
                result["identity_review"] = identity_review
                result["identity_review_flags"] = record.get("review_flags", [])
                result["prompt_version"] = PROMPT_VERSION
                result["claim_eligible"] = False
                result["publication_status"] = "not_approved"
                _write_private_json(artifact_path, result)
                sources[source_id] = {
                    "blob_sha": blob_sha,
                    "status": "completed",
                    "candidate_count": result["candidate_count"],
                    "output_file": output_name,
                    "identity_review": identity_review,
                    "error_class": None,
                }
                processed += 1
            except Exception as exc:
                failed += 1
                diagnostic = _safe_exception_chain(exc)
                safe_class = diagnostic.split(" -> ", 1)[0]
                if isinstance(source_id, str) and SOURCE_ID_RE.fullmatch(source_id):
                    sources[source_id] = {
                        "blob_sha": (record.get("git_blob_shas") or [None])[0],
                        "status": "failed",
                        "candidate_count": 0,
                        "output_file": None,
                        "identity_review": record.get("identity_review"),
                        "error_class": safe_class,
                    }
            _save_progress(progress_path, progress)

        print(json.dumps({
            "status": "partial_failure" if failed else "ok",
            "selected_pending": len(pending),
            "eligible": eligible,
            "processed": processed,
            "skipped": skipped,
            "failed": failed,
            "identity_review_sources": identity_review_count,
        }, sort_keys=True))
        return 1 if failed else 0
    except Exception as exc:
        print(
            "Private transcript batch extraction could not start "
            f"(error_class={_safe_exception_chain(exc).split(' -> ', 1)[0]}). "
            "Private paths and values were suppressed.",
            file=sys.stderr,
        )
        return 2


if __name__ == "__main__":
    raise SystemExit(main())
