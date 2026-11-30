"""Private SQLite backup, verification, inventory, and retention helpers.

Backups remain unencrypted and must be stored on separately approved encrypted
and access-controlled storage.
"""
from __future__ import annotations

import hashlib
import json
import os
import sqlite3
from datetime import datetime, timezone
from pathlib import Path

from .filesystem_security import ensure_private_directory

MANIFEST_SCHEMA_VERSION = 1
BACKUP_GLOB = "*.sqlite3"
_HASH_CHUNK_SIZE = 1024 * 1024


def _create_exclusive_private_file(path: Path) -> None:
    """Reserve a new destination without following or replacing existing paths."""
    descriptor = os.open(path, os.O_CREAT | os.O_EXCL | os.O_WRONLY, 0o600)
    os.close(descriptor)


def _manifest_path(backup: Path) -> Path:
    return backup.with_name(backup.name + ".manifest.json")


def _sha256_file(path: Path) -> str:
    digest = hashlib.sha256()
    with path.open("rb") as stream:
        while chunk := stream.read(_HASH_CHUNK_SIZE):
            digest.update(chunk)
    return digest.hexdigest()


def _sqlite_integrity(path: Path) -> str:
    with sqlite3.connect(path.resolve().as_uri() + "?mode=ro", uri=True) as connection:
        return connection.execute("PRAGMA integrity_check").fetchone()[0]


def _write_manifest(backup: Path) -> Path:
    manifest_path = _manifest_path(backup)
    payload = {
        "schema_version": MANIFEST_SCHEMA_VERSION,
        "format": "sqlite-online-backup",
        "created_at": datetime.now(timezone.utc).isoformat().replace("+00:00", "Z"),
        "size_bytes": backup.stat().st_size,
        "sha256": _sha256_file(backup),
        "integrity": _sqlite_integrity(backup),
    }
    encoded = (json.dumps(payload, sort_keys=True, indent=2) + "\n").encode("utf-8")
    descriptor = os.open(manifest_path, os.O_CREAT | os.O_EXCL | os.O_WRONLY, 0o600)
    try:
        with os.fdopen(descriptor, "wb") as stream:
            stream.write(encoded)
            stream.flush()
            os.fsync(stream.fileno())
    except Exception:
        manifest_path.unlink(missing_ok=True)
        raise
    try:
        manifest_path.chmod(0o600)
    except OSError:
        pass
    return manifest_path


def _read_manifest(backup: Path) -> dict | None:
    path = _manifest_path(backup)
    if path.is_symlink():
        raise ValueError("backup manifest must not be a symlink")
    if not path.exists():
        return None
    try:
        data = json.loads(path.read_text(encoding="utf-8"))
    except (OSError, UnicodeError, json.JSONDecodeError) as exc:
        raise ValueError("backup manifest is unreadable or invalid JSON") from exc
    if not isinstance(data, dict):
        raise ValueError("backup manifest must be a JSON object")
    required = {"schema_version", "format", "created_at", "size_bytes", "sha256", "integrity"}
    if set(data) != required:
        raise ValueError("backup manifest has missing or unexpected fields")
    if data["schema_version"] != MANIFEST_SCHEMA_VERSION or data["format"] != "sqlite-online-backup":
        raise ValueError("unsupported backup manifest schema or format")
    if not isinstance(data["created_at"], str):
        raise ValueError("backup manifest created_at must be a string")
    try:
        created_at = datetime.fromisoformat(data["created_at"].replace("Z", "+00:00"))
    except ValueError as exc:
        raise ValueError("backup manifest created_at is not a valid timestamp") from exc
    if created_at.tzinfo is None or created_at.utcoffset() != timezone.utc.utcoffset(None):
        raise ValueError("backup manifest created_at must be a UTC timestamp")
    if isinstance(data["size_bytes"], bool) or not isinstance(data["size_bytes"], int) or data["size_bytes"] < 0:
        raise ValueError("backup manifest size_bytes must be a non-negative integer")
    if not isinstance(data["sha256"], str) or len(data["sha256"]) != 64:
        raise ValueError("backup manifest sha256 is invalid")
    if any(ch not in "0123456789abcdef" for ch in data["sha256"]):
        raise ValueError("backup manifest sha256 is invalid")
    if data["integrity"] != "ok":
        raise ValueError("backup manifest does not record successful SQLite integrity")
    return data


def verify_backup(backup_path: str | Path) -> dict:
    """Verify a backup and its manifest; missing manifests are legacy, not trusted."""
    backup = Path(backup_path).expanduser()
    if backup.is_symlink() or not backup.is_file():
        return {"backup_path": str(backup), "status": "invalid", "reason": "backup is not a regular file"}
    try:
        manifest = _read_manifest(backup)
        integrity = _sqlite_integrity(backup)
        if integrity != "ok":
            raise ValueError("SQLite integrity check failed")
        if manifest is None:
            return {
                "backup_path": str(backup),
                "status": "legacy",
                "integrity": "ok",
                "encrypted": False,
                "size_bytes": backup.stat().st_size,
                "sha256": _sha256_file(backup),
            }
        size = backup.stat().st_size
        digest = _sha256_file(backup)
        if size != manifest["size_bytes"]:
            raise ValueError("backup size does not match manifest")
        if digest != manifest["sha256"]:
            raise ValueError("backup SHA-256 does not match manifest")
        return {
            "backup_path": str(backup),
            "status": "verified",
            "integrity": "ok",
            "encrypted": False,
            "size_bytes": size,
            "sha256": digest,
            "created_at": manifest["created_at"],
            "manifest_path": str(_manifest_path(backup)),
        }
    except (OSError, sqlite3.Error, ValueError) as exc:
        return {"backup_path": str(backup), "status": "invalid", "reason": str(exc)}


def backup_database(source_path: str | Path, destination_path: str | Path) -> dict:
    source = Path(source_path).expanduser()
    destination = Path(destination_path).expanduser()
    if not source.is_file() or source.resolve() == destination.resolve():
        raise ValueError("source database must exist and destination must be different")
    if destination.exists():
        raise FileExistsError("refusing to overwrite an existing backup")
    if destination.parent.resolve() == Path.cwd().resolve():
        raise ValueError("store backups in a dedicated private directory, not the repository root")
    ensure_private_directory(destination.parent)
    created = False
    manifest_created = False
    try:
        # O_EXCL also rejects dangling symlinks and closes the check-then-create
        # race in which two backup processes could open the same destination.
        _create_exclusive_private_file(destination)
        created = True
        with sqlite3.connect(str(source)) as src, sqlite3.connect(str(destination)) as dst:
            src.backup(dst)
            check = dst.execute("PRAGMA integrity_check").fetchone()[0]
            if check != "ok":
                raise sqlite3.DatabaseError("backup integrity check failed")
        manifest = _write_manifest(destination)
        manifest_created = True
        try:
            destination.chmod(0o600)
        except OSError:
            pass
    except Exception:
        if manifest_created:
            _manifest_path(destination).unlink(missing_ok=True)
        if created:
            destination.unlink(missing_ok=True)
        raise
    result = verify_backup(destination)
    if result["status"] != "verified":
        _manifest_path(destination).unlink(missing_ok=True)
        destination.unlink(missing_ok=True)
        raise sqlite3.DatabaseError("new backup failed manifest verification")
    return {
        "backup_path": str(destination),
        "manifest_path": str(manifest),
        "integrity": "ok",
        "sha256": result["sha256"],
        "encrypted": False,
    }


def restore_database(backup_path: str | Path, destination_path: str | Path) -> dict:
    backup = Path(backup_path).expanduser()
    destination = Path(destination_path).expanduser()
    if not backup.is_file() or backup.is_symlink() or destination.exists() or backup.resolve() == destination.resolve():
        raise ValueError("backup must be a regular file and restore destination must be new")
    verification = verify_backup(backup)
    if verification["status"] not in {"verified", "legacy"}:
        raise ValueError("backup verification failed: " + verification.get("reason", "invalid backup"))
    if destination.parent.resolve() == Path.cwd().resolve():
        raise ValueError("restore into a private local directory, not repository root")
    ensure_private_directory(destination.parent)
    created = False
    try:
        _create_exclusive_private_file(destination)
        created = True
        with sqlite3.connect(backup.resolve().as_uri() + "?mode=ro", uri=True) as src, sqlite3.connect(str(destination)) as dst:
            if src.execute("PRAGMA integrity_check").fetchone()[0] != "ok":
                raise sqlite3.DatabaseError("backup integrity check failed")
            src.backup(dst)
            if dst.execute("PRAGMA integrity_check").fetchone()[0] != "ok":
                raise sqlite3.DatabaseError("restored database integrity check failed")
        try:
            destination.chmod(0o600)
        except OSError:
            pass
    except Exception:
        if created:
            destination.unlink(missing_ok=True)
        raise
    return {
        "restored_path": str(destination),
        "integrity": "ok",
        "encrypted": False,
        "backup_verification": verification["status"],
    }


def _inventory_sort_key(item: dict) -> tuple[float, str]:
    created_at = item.get("created_at")
    if created_at:
        timestamp = datetime.fromisoformat(created_at.replace("Z", "+00:00")).timestamp()
    else:
        timestamp = Path(item["backup_path"]).lstat().st_mtime
    return timestamp, item["backup_path"]


def inventory_backups(directory: str | Path) -> list[dict]:
    root = Path(directory).expanduser()
    if root.is_symlink() or not root.is_dir():
        raise ValueError("backup directory must be an existing real directory")
    entries = [verify_backup(path) for path in root.glob(BACKUP_GLOB)]
    return sorted(entries, key=_inventory_sort_key, reverse=True)


def plan_retention(
    directory: str | Path,
    *,
    keep_last: int = 3,
    active_database: str | Path | None = None,
) -> dict:
    if isinstance(keep_last, bool) or not isinstance(keep_last, int) or keep_last < 1:
        raise ValueError("keep_last must be an integer of at least 1")
    inventory = inventory_backups(directory)
    eligible = [item for item in inventory if item["status"] in {"verified", "legacy"}]
    active = Path(active_database).expanduser().resolve() if active_database is not None else None
    protected = []
    candidates = []
    for item in eligible:
        path = Path(item["backup_path"])
        if active is not None and path.resolve() == active:
            protected.append(item["backup_path"])
        else:
            candidates.append(item)
    keep = candidates[:keep_last]
    delete = candidates[keep_last:]
    # Preserve at least one verified backup whenever one exists. A newer legacy
    # backup must not displace the final digest-verified snapshot from retention.
    verified_candidates = [item for item in candidates if item["status"] == "verified"]
    if verified_candidates and not any(item["status"] == "verified" for item in keep):
        protected_verified = verified_candidates[0]
        if protected_verified in delete:
            delete.remove(protected_verified)
            keep.append(protected_verified)
    # If there are no verified backups, preserve at least one integrity-checked
    # legacy backup instead.
    if not verified_candidates and candidates and not keep and delete:
        keep.append(delete.pop(0))
    return {
        "directory": str(Path(directory).expanduser()),
        "keep_last": keep_last,
        "keep": [item["backup_path"] for item in keep],
        "protected_active_database": protected,
        "delete": [item["backup_path"] for item in delete],
        "invalid": [item for item in inventory if item["status"] == "invalid"],
        "legacy": [item["backup_path"] for item in inventory if item["status"] == "legacy"],
        "dry_run": True,
    }


def apply_retention(
    directory: str | Path,
    *,
    keep_last: int = 3,
    active_database: str | Path | None = None,
) -> dict:
    plan = plan_retention(directory, keep_last=keep_last, active_database=active_database)
    if active_database is None:
        raise ValueError("active_database is required before applying destructive retention")
    removed = []
    for value in plan["delete"]:
        backup = Path(value)
        # Re-check immediately before unlinking. Invalid, symlinked, or changed
        # files are retained for manual inspection.
        if backup.is_symlink() or verify_backup(backup)["status"] not in {"verified", "legacy"}:
            continue
        manifest = _manifest_path(backup)
        if manifest.is_symlink():
            continue
        backup.unlink()
        if manifest.exists():
            manifest.unlink()
        removed.append(str(backup))
    plan["removed"] = removed
    plan["dry_run"] = False
    return plan
