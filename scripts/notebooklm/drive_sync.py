"""Least-privilege Google Drive publisher for versioned NotebookLM source files.

The adapter operates only inside a user-selected Drive folder, uses the
drive.file OAuth scope, keeps its sync index in a private local state file, and
never grants sharing permissions. NotebookLM ingestion/refresh remains a
separate, user-visible action.
"""

from __future__ import annotations

import hashlib
import json
import mimetypes
import os
import random
import tempfile
import time
import uuid
from datetime import datetime, timezone
from pathlib import Path
from typing import Callable
from urllib.error import HTTPError, URLError
from urllib.parse import quote, urlencode, urlsplit
from urllib.request import Request, urlopen

DRIVE_API_ROOT = "https://www.googleapis.com"
DRIVE_UPLOAD_ROOT = "https://www.googleapis.com/upload"
DRIVE_FILE_SCOPE = "https://www.googleapis.com/auth/drive.file"
MULTIPART_LIMIT = 5 * 1024 * 1024
DEFAULT_CHUNK_SIZE = 8 * 1024 * 1024
FILE_FIELDS = (
    "id,name,mimeType,parents,appProperties,webViewLink,md5Checksum,"
    "headRevisionId,modifiedTime,trashed"
)
NOTEBOOK_SOURCE_MIME_TYPES = {
    "application/pdf",
    "application/vnd.openxmlformats-officedocument.wordprocessingml.document",
    "application/vnd.openxmlformats-officedocument.presentationml.presentation",
    "application/epub+zip",
    "application/vnd.oasis.opendocument.text",
    "application/x-hwp",
    "application/x-hwp-v5",
    "application/haansofthwp",
    "application/hwp+zip",
    "application/rtf",
    "text/rtf",
    "text/csv",
    "text/plain",
    "text/markdown",
    "image/avif",
    "image/bmp",
    "image/gif",
    "image/heic",
    "image/heif",
    "image/jpeg",
    "image/png",
    "image/tiff",
    "image/webp",
}


class DriveSyncError(RuntimeError):
    def __init__(self, message: str, *, status_code: int | None = None, reason: str = ""):
        super().__init__(message)
        self.status_code = status_code
        self.reason = reason


class DriveAuthenticationError(DriveSyncError):
    pass


class DriveRateLimitError(DriveSyncError):
    pass


class DriveNotFoundError(DriveSyncError):
    pass


class DriveConflictError(DriveSyncError):
    pass


class DriveConsentRequiredError(DriveSyncError):
    pass


class DriveTransportError(DriveSyncError):
    pass


def _default_transport(method, url, headers, body, timeout):
    request = Request(url, data=body, headers=headers, method=method)
    try:
        with urlopen(request, timeout=timeout) as response:
            return response.status, response.headers, response.read()
    except HTTPError as exc:
        return exc.code, exc.headers, exc.read()


def _json_body(raw: bytes) -> dict:
    if not raw:
        return {}
    try:
        value = json.loads(raw.decode("utf-8"))
    except (UnicodeDecodeError, json.JSONDecodeError):
        return {"_raw_error": "non-JSON response"}
    return value if isinstance(value, dict) else {"_value": value}


def _safe_id(value: str, label: str) -> str:
    if (
        not isinstance(value, str)
        or not value.strip()
        or len(value) > 256
        or any(character in value for character in "/?#\r\n")
    ):
        raise ValueError(f"{label} must be a non-empty Drive identifier")
    return value.strip()


def _safe_component(value: str, label: str) -> str:
    if (
        not isinstance(value, str)
        or not value.strip()
        or len(value) > 100
        or any(
            character
            not in "abcdefghijklmnopqrstuvwxyzABCDEFGHIJKLMNOPQRSTUVWXYZ0123456789._-"
            for character in value
        )
    ):
        raise ValueError(f"{label} must contain only letters, numbers, dot, underscore, or hyphen")
    return value


def _escape_drive_query(value: str) -> str:
    return value.replace("\\", "\\\\").replace("'", "\\'")


def _hash_file(path: Path) -> tuple[str, str, int]:
    sha256 = hashlib.sha256()
    md5 = hashlib.md5(usedforsecurity=False)
    size = 0
    with path.open("rb") as handle:
        while chunk := handle.read(1024 * 1024):
            size += len(chunk)
            sha256.update(chunk)
            md5.update(chunk)
    return sha256.hexdigest(), md5.hexdigest(), size


def _retry_delay(headers, attempt: int, base: float, jitter: Callable[[], float]) -> float:
    headers = headers or {}
    retry_after = headers.get("Retry-After") or headers.get("retry-after")
    if retry_after:
        try:
            return max(0.0, float(retry_after))
        except ValueError:
            pass
    return base * (2**attempt) * (0.5 + jitter())


class DriveSyncStateStore:
    """Private local mapping of stable source IDs to Drive file IDs; never stores tokens."""

    def __init__(self, path: str | Path):
        self.path = Path(path).expanduser()

    @staticmethod
    def key(folder_id: str, pack_id: str, source_id: str) -> str:
        value = f"{folder_id}|{pack_id}|{source_id}".encode("utf-8")
        return hashlib.sha256(value).hexdigest()

    def _read(self) -> dict:
        if not self.path.exists():
            return {"schema_version": 1, "files": {}}
        try:
            value = json.loads(self.path.read_text(encoding="utf-8"))
        except (OSError, json.JSONDecodeError) as exc:
            raise DriveSyncError(f"unable to read private Drive sync state: {exc}") from exc
        if (
            not isinstance(value, dict)
            or value.get("schema_version") != 1
            or not isinstance(value.get("files"), dict)
        ):
            raise DriveSyncError("private Drive sync state has an unsupported schema")
        return value

    def _write(self, value: dict) -> None:
        self.path.parent.mkdir(parents=True, exist_ok=True)
        descriptor, temporary_name = tempfile.mkstemp(
            prefix=".drive-sync-state-", dir=self.path.parent
        )
        try:
            os.chmod(temporary_name, 0o600)
            with os.fdopen(descriptor, "w", encoding="utf-8") as handle:
                json.dump(value, handle, sort_keys=True, indent=2)
                handle.write("\n")
                handle.flush()
                os.fsync(handle.fileno())
            os.replace(temporary_name, self.path)
            os.chmod(self.path, 0o600)
        except Exception:
            try:
                os.close(descriptor)
            except OSError:
                pass
            try:
                os.unlink(temporary_name)
            except OSError:
                pass
            raise

    def get(self, folder_id: str, pack_id: str, source_id: str) -> dict | None:
        return self._read()["files"].get(self.key(folder_id, pack_id, source_id))

    def put(self, record: dict) -> None:
        state = self._read()
        key = self.key(record["folder_id"], record["pack_id"], record["source_id"])
        previous = state["files"].get(key, {})
        history = list(previous.get("history", []))
        if previous and (
            previous.get("version") != record["version"]
            or previous.get("sha256") != record["sha256"]
            or previous.get("head_revision_id") != record.get("head_revision_id")
            or previous.get("release_tag") != record["release_tag"]
        ):
            history.append(
                {
                    "version": previous.get("version"),
                    "sha256": previous.get("sha256"),
                    "md5_checksum": previous.get("md5_checksum"),
                    "head_revision_id": previous.get("head_revision_id"),
                    "release_tag": previous.get("release_tag"),
                    "synced_at_utc": previous.get("synced_at_utc"),
                }
            )
        state["files"][key] = {
            "folder_id": record["folder_id"],
            "pack_id": record["pack_id"],
            "source_id": record["source_id"],
            "file_id": record["file_id"],
            "version": record["version"],
            "sha256": record["sha256"],
            "md5_checksum": record.get("md5_checksum"),
            "head_revision_id": record.get("head_revision_id"),
            "web_view_link": record.get("web_view_link"),
            "name": record["name"],
            "mime_type": record["mime_type"],
            "release_tag": record["release_tag"],
            "history": history,
            "synced_at_utc": datetime.now(timezone.utc).isoformat(),
        }
        self._write(state)

    def export_manifest(self) -> dict:
        state = self._read()
        return {
            "schema_version": 1,
            "generated_at_utc": datetime.now(timezone.utc).isoformat(),
            "files": sorted(
                state["files"].values(),
                key=lambda item: (
                    item["pack_id"],
                    item["source_id"],
                    item["version"],
                ),
            ),
        }


class GoogleDriveApi:
    """Small Drive v3 client with safe retries and resumable uploads."""

    def __init__(
        self,
        token_provider: Callable[[], str],
        *,
        transport=None,
        timeout: float = 60.0,
        max_retries: int = 3,
        backoff_base: float = 0.5,
        sleep: Callable[[float], None] = time.sleep,
        jitter: Callable[[], float] = random.random,
        chunk_size: int = DEFAULT_CHUNK_SIZE,
    ):
        if not callable(token_provider):
            raise ValueError("token_provider must be callable")
        if type(max_retries) is not int or not 0 <= max_retries <= 8:
            raise ValueError("max_retries must be between 0 and 8")
        if chunk_size < 256 * 1024 or chunk_size % (256 * 1024):
            raise ValueError("chunk_size must be a multiple of 256 KiB")
        self.token_provider = token_provider
        self.transport = transport or _default_transport
        self.timeout = timeout
        self.max_retries = max_retries
        self.backoff_base = backoff_base
        self.sleep = sleep
        self.jitter = jitter
        self.chunk_size = chunk_size

    @staticmethod
    def capabilities() -> dict:
        return {
            "api": "Google Drive API v3",
            "oauth_scope": DRIVE_FILE_SCOPE,
            "folder_selection": "caller supplies a folder ID selected/authorized by the user",
            "supported": [
                "list files in the selected folder",
                "get file metadata",
                "create/update binary source files",
                "multipart uploads up to 5 MiB",
                "resumable uploads above 5 MiB",
                "private sync manifest export",
            ],
            "unsupported": [
                "scan the user's entire Drive",
                "create Google Docs documents",
                "grant public or external sharing permissions",
                "delete or trash user files",
                "trigger NotebookLM ingestion or refresh",
            ],
        }

    def _headers(self, extra: dict | None = None) -> dict:
        token = self.token_provider()
        if not isinstance(token, str) or not token.strip():
            raise DriveAuthenticationError("OAuth token provider returned no access token")
        headers = {
            "Authorization": "Bearer " + token,
            "Accept": "application/json",
        }
        if extra:
            headers.update(extra)
        return headers

    def _send(
        self,
        method: str,
        url: str,
        *,
        body: bytes | None = None,
        headers: dict | None = None,
        retry_safe: bool = False,
        include_auth: bool = True,
        retry_429: bool = True,
    ):
        last_error = None
        for attempt in range(self.max_retries + 1):
            request_headers = self._headers(headers) if include_auth else {
                "Accept": "application/json",
                **(headers or {}),
            }
            try:
                status, response_headers, raw = self.transport(
                    method, url, request_headers, body, self.timeout
                )
            except (URLError, TimeoutError, OSError) as exc:
                last_error = exc
                if retry_safe and attempt < self.max_retries:
                    self.sleep(
                        self.backoff_base * (2**attempt) * (0.5 + self.jitter())
                    )
                    continue
                raise DriveTransportError(
                    "Drive API transport failed; credentials and upload-session "
                    "URLs were not logged"
                ) from exc
            response_headers = response_headers or {}
            response_headers = response_headers or {}
            if status == 429 and retry_429 and attempt < self.max_retries:
                self.sleep(
                    _retry_delay(
                        response_headers, attempt, self.backoff_base, self.jitter
                    )
                )
                continue
            if status == 403 and attempt < self.max_retries:
                error = _json_body(raw).get("error", {})
                reasons = [
                    str(item.get("reason"))
                    for item in error.get("errors", [])
                    if isinstance(item, dict) and item.get("reason")
                ] if isinstance(error, dict) else []
                if any(
                    reason in {"rateLimitExceeded", "userRateLimitExceeded"}
                    for reason in reasons
                ):
                    self.sleep(
                        _retry_delay(
                            response_headers, attempt, self.backoff_base, self.jitter
                        )
                    )
                    continue
            if retry_safe and 500 <= status <= 599 and attempt < self.max_retries:
                self.sleep(
                    _retry_delay(
                        response_headers, attempt, self.backoff_base, self.jitter
                    )
                )
                continue
            return status, response_headers, raw
        raise DriveTransportError("Drive API request failed after bounded retries") from last_error

    def _raise_for_status(self, status: int, raw: bytes) -> dict:
        payload = _json_body(raw)
        error = payload.get("error", {})
        reason = ""
        message = "Google Drive API request failed"
        if isinstance(error, dict):
            message = str(error.get("message") or message)
            details = error.get("errors", [])
            if details and isinstance(details[0], dict):
                reason = str(details[0].get("reason") or "")
            reason = reason or str(error.get("status") or "")
        if status in {401, 403}:
            if reason in {"rateLimitExceeded", "userRateLimitExceeded"}:
                raise DriveRateLimitError(
                    "Google Drive API rate limit reached",
                    status_code=status,
                    reason=reason,
                )
            raise DriveAuthenticationError(
                "Google Drive authorization failed; verify drive.file scope "
                "and selected-folder access",
                status_code=status,
                reason=reason,
            )
        if status == 404:
            raise DriveNotFoundError(
                "Drive file or selected folder was not found or is not accessible",
                status_code=status,
                reason=reason,
            )
        if status == 409:
            raise DriveConflictError(
                "Google Drive reported a file conflict",
                status_code=status,
                reason=reason,
            )
        if status == 429:
            raise DriveRateLimitError(
                "Google Drive API rate limit remained after bounded retries",
                status_code=status,
                reason=reason,
            )
        raise DriveSyncError(
            f"Google Drive API request failed ({status}): {message}",
            status_code=status,
            reason=reason,
        )

    def _json_request(
        self,
        method: str,
        url: str,
        *,
        payload: dict | None = None,
        retry_safe: bool = False,
    ) -> dict:
        body = None if payload is None else json.dumps(payload).encode("utf-8")
        headers = {"Content-Type": "application/json"} if body is not None else None
        status, _response_headers, raw = self._send(
            method,
            url,
            body=body,
            headers=headers,
            retry_safe=retry_safe,
        )
        if not 200 <= status < 300:
            self._raise_for_status(status, raw)
        return _json_body(raw)

    def get_file(self, file_id: str) -> dict:
        file_id = _safe_id(file_id, "file_id")
        query = urlencode(
            {"fields": FILE_FIELDS, "supportsAllDrives": "true"}
        )
        return self._json_request(
            "GET",
            f"{DRIVE_API_ROOT}/drive/v3/files/{quote(file_id, safe='')}?{query}",
            retry_safe=True,
        )

    def list_files_by_key(self, folder_id: str, app_key: str) -> list[dict]:
        folder_id = _safe_id(folder_id, "folder_id")
        app_key = _safe_id(app_key, "app_key")
        escaped_folder = _escape_drive_query(folder_id)
        escaped_key = _escape_drive_query(app_key)
        query = (
            f"'{escaped_folder}' in parents and trashed = false and "
            f"appProperties has {{ key='openIeltsKey' and value='{escaped_key}' }}"
        )
        files = []
        page_token = None
        seen_tokens = set()
        for _ in range(1000):
            params = {
                "q": query,
                "pageSize": 100,
                "spaces": "drive",
                "supportsAllDrives": "true",
                "includeItemsFromAllDrives": "true",
                "fields": f"nextPageToken,files({FILE_FIELDS})",
            }
            if page_token:
                params["pageToken"] = page_token
            response = self._json_request(
                "GET",
                f"{DRIVE_API_ROOT}/drive/v3/files?{urlencode(params)}",
                retry_safe=True,
            )
            files.extend(response.get("files", []))
            page_token = response.get("nextPageToken")
            if not page_token:
                return files
            if page_token in seen_tokens:
                raise DriveSyncError("Drive pagination returned a repeated page token")
            seen_tokens.add(page_token)
        raise DriveSyncError("Drive pagination exceeded the bounded page limit")

    def update_metadata(self, file_id: str, metadata: dict) -> dict:
        file_id = _safe_id(file_id, "file_id")
        query = urlencode(
            {"supportsAllDrives": "true", "fields": FILE_FIELDS}
        )
        return self._json_request(
            "PATCH",
            f"{DRIVE_API_ROOT}/drive/v3/files/{quote(file_id, safe='')}?{query}",
            payload=metadata,
            retry_safe=True,
        )

    def _multipart_upload(
        self,
        path: Path,
        *,
        metadata: dict,
        file_id: str | None,
        mime_type: str,
    ) -> dict:
        boundary = "drive-sync-" + uuid.uuid4().hex
        body = (
            b"--" + boundary.encode("ascii") + b"\r\n"
            b"Content-Type: application/json; charset=UTF-8\r\n\r\n"
            + json.dumps(metadata).encode("utf-8")
            + b"\r\n--"
            + boundary.encode("ascii")
            + b"\r\nContent-Type: "
            + mime_type.encode("ascii")
            + b"\r\n\r\n"
            + path.read_bytes()
            + b"\r\n--"
            + boundary.encode("ascii")
            + b"--\r\n"
        )
        resource = "/drive/v3/files" + (
            "/" + quote(file_id, safe="") if file_id else ""
        )
        upload_parameters = {
            "uploadType": "multipart",
            "supportsAllDrives": "true",
            "fields": FILE_FIELDS,
        }
        query = urlencode(upload_parameters)
        method = "PATCH" if file_id else "POST"
        status, _headers, raw = self._send(
            method,
            DRIVE_UPLOAD_ROOT + resource + "?" + query,
            body=body,
            headers={
                "Content-Type": f"multipart/related; boundary={boundary}"
            },
            retry_safe=False,
        )
        if not 200 <= status < 300:
            self._raise_for_status(status, raw)
        return _json_body(raw)

    @staticmethod
    def _upload_offset(response_headers) -> int:
        value = (response_headers or {}).get("Range") or (
            response_headers or {}
        ).get("range")
        if not value:
            return 0
        try:
            return int(value.rsplit("-", 1)[1]) + 1
        except (IndexError, ValueError):
            raise DriveSyncError("Drive returned an invalid resumable upload range")

    def _query_resumable_session(self, session_url: str, total: int):
        for attempt in range(self.max_retries + 1):
            status, headers, raw = self._send(
                "PUT",
                session_url,
                body=b"",
                headers={
                    "Content-Length": "0",
                    "Content-Range": f"bytes */{total}",
                },
                retry_safe=False,
                include_auth=True,
                retry_429=False,
            )
            if status in {200, 201}:
                return total, _json_body(raw)
            if status == 308:
                return self._upload_offset(headers), None
            if status in {404, 410}:
                raise DriveSyncError("Drive resumable upload session expired")
            if status == 429 or 500 <= status <= 599:
                if attempt < self.max_retries:
                    self.sleep(
                        _retry_delay(
                            headers, attempt, self.backoff_base, self.jitter
                        )
                    )
                    continue
                raise DriveRateLimitError(
                    "Drive resumable upload status could not be confirmed",
                    status_code=status,
                )
            self._raise_for_status(status, raw)
        raise DriveSyncError("Drive resumable upload status could not be confirmed")

    def _resumable_upload(
        self,
        path: Path,
        *,
        metadata: dict,
        file_id: str | None,
        mime_type: str,
        total: int,
    ) -> dict:
        resource = "/drive/v3/files" + (
            "/" + quote(file_id, safe="") if file_id else ""
        )
        upload_parameters = {
            "uploadType": "resumable",
            "supportsAllDrives": "true",
            "fields": FILE_FIELDS,
        }
        query = urlencode(upload_parameters)
        method = "PATCH" if file_id else "POST"
        status, response_headers, raw = self._send(
            method,
            DRIVE_UPLOAD_ROOT + resource + "?" + query,
            body=json.dumps(metadata).encode("utf-8"),
            headers={
                "Content-Type": "application/json; charset=UTF-8",
                "X-Upload-Content-Type": mime_type,
                "X-Upload-Content-Length": str(total),
            },
            retry_safe=False,
        )
        if not 200 <= status < 300:
            self._raise_for_status(status, raw)
        session_url = (
            response_headers.get("Location")
            or response_headers.get("location")
        )
        parsed = urlsplit(session_url or "")
        if (
            parsed.scheme != "https"
            or parsed.hostname != "www.googleapis.com"
            or not parsed.path.startswith("/upload/")
        ):
            raise DriveSyncError("Drive did not return a valid resumable upload session")

        offset = 0
        chunk_retry_attempts = 0
        with path.open("rb") as handle:
            while offset < total:
                handle.seek(offset)
                chunk = handle.read(min(self.chunk_size, total - offset))
                if not chunk:
                    raise DriveSyncError("local file ended before resumable upload completed")
                end = offset + len(chunk) - 1
                try:
                    status, headers, raw = self._send(
                        "PUT",
                        session_url,
                        body=chunk,
                        headers={
                            "Content-Type": mime_type,
                            "Content-Length": str(len(chunk)),
                            "Content-Range": f"bytes {offset}-{end}/{total}",
                        },
                        retry_safe=False,
                        include_auth=True,
                        retry_429=False,
                    )
                except DriveTransportError:
                    if chunk_retry_attempts >= self.max_retries:
                        raise
                    chunk_retry_attempts += 1
                    previous_offset = offset
                    offset, completed = self._query_resumable_session(
                        session_url, total
                    )
                    if completed is not None:
                        return completed
                    if offset > previous_offset:
                        chunk_retry_attempts = 0
                    continue

                if status in {200, 201}:
                    return _json_body(raw)
                if status == 308:
                    next_offset = self._upload_offset(headers)
                    if next_offset < offset or next_offset > total:
                        raise DriveSyncError("Drive returned an invalid resumable upload offset")
                    if next_offset == offset:
                        if chunk_retry_attempts >= self.max_retries:
                            raise DriveRateLimitError(
                                "Drive resumable upload made no progress after bounded retries"
                            )
                        chunk_retry_attempts += 1
                        previous_offset = offset
                        next_offset, completed = self._query_resumable_session(
                            session_url, total
                        )
                        if completed is not None:
                            return completed
                        if next_offset > previous_offset:
                            chunk_retry_attempts = 0
                    else:
                        chunk_retry_attempts = 0
                    offset = next_offset
                    continue
                if status == 429 or 500 <= status <= 599:
                    if chunk_retry_attempts >= self.max_retries:
                        raise DriveRateLimitError(
                            "Drive resumable upload chunk failed after bounded retries",
                            status_code=status,
                        )
                    self.sleep(
                        _retry_delay(
                            headers,
                            chunk_retry_attempts,
                            self.backoff_base,
                            self.jitter,
                        )
                    )
                    chunk_retry_attempts += 1
                    previous_offset = offset
                    offset, completed = self._query_resumable_session(
                        session_url, total
                    )
                    if completed is not None:
                        return completed
                    if offset > previous_offset:
                        chunk_retry_attempts = 0
                    continue
                self._raise_for_status(status, raw)
        raise DriveSyncError("Drive resumable upload ended without a completed file")

    def upload_file(
        self,
        path: str | Path,
        *,
        metadata: dict,
        mime_type: str,
        file_id: str | None = None,
    ) -> dict:
        path = Path(path).expanduser()
        if not path.is_file():
            raise ValueError("Drive upload path must be a regular file")
        size = path.stat().st_size
        if size <= 0:
            raise ValueError("Drive upload file must not be empty")
        if size <= MULTIPART_LIMIT:
            return self._multipart_upload(
                path,
                metadata=metadata,
                file_id=file_id,
                mime_type=mime_type,
            )
        return self._resumable_upload(
            path,
            metadata=metadata,
            file_id=file_id,
            mime_type=mime_type,
            total=size,
        )


class DriveSyncPublisher:
    """Preview and synchronize versioned binary NotebookLM source files."""

    def __init__(
        self,
        api: GoogleDriveApi,
        state_store: DriveSyncStateStore,
    ):
        self.api = api
        self.state_store = state_store

    @staticmethod
    def _metadata(
        *,
        folder_id: str,
        pack_id: str,
        source_id: str,
        version: str,
        release_tag: str,
        name: str,
        mime_type: str,
        digest: str,
    ) -> tuple[str, dict]:
        key_material = f"{folder_id}|{pack_id}|{source_id}".encode("utf-8")
        app_key = hashlib.sha256(key_material).hexdigest()
        app_properties = {
            "openIeltsKey": app_key,
            "openIeltsPackId": pack_id,
            "openIeltsSourceId": source_id,
            "openIeltsVersion": version,
            "openIeltsSha256": digest,
            "openIeltsReleaseTag": release_tag,
        }
        metadata = {
            "name": name,
            "mimeType": mime_type,
            "appProperties": app_properties,
        }
        return app_key, metadata

    def _prepare_asset(
        self,
        folder_id: str,
        pack_id: str,
        version: str,
        release_tag: str,
        asset: dict,
    ) -> dict:
        if not isinstance(asset, dict):
            raise ValueError("each asset must be an object")
        source_id = _safe_component(asset.get("source_id"), "source_id")
        path = Path(asset.get("file_path", "")).expanduser()
        if not path.is_file():
            raise ValueError(f"asset file does not exist: {path}")
        name = asset.get("display_name") or path.name
        if not isinstance(name, str) or not name.strip() or len(name) > 255:
            raise ValueError("display_name must be 1–255 characters")
        mime_type = asset.get("mime_type") or mimetypes.guess_type(path.name)[0]
        if mime_type not in NOTEBOOK_SOURCE_MIME_TYPES and not (
            isinstance(mime_type, str) and mime_type.startswith("audio/")
        ):
            raise ValueError(f"unsupported NotebookLM source MIME type: {mime_type}")
        digest, md5, size = _hash_file(path)
        app_key, metadata = self._metadata(
            folder_id=folder_id,
            pack_id=pack_id,
            source_id=source_id,
            version=version,
            release_tag=release_tag,
            name=name,
            mime_type=mime_type,
            digest=digest,
        )
        return {
            "folder_id": folder_id,
            "pack_id": pack_id,
            "source_id": source_id,
            "version": version,
            "release_tag": release_tag,
            "path": path,
            "name": name,
            "mime_type": mime_type,
            "sha256": digest,
            "md5_checksum": md5,
            "size": size,
            "app_key": app_key,
            "metadata": {
                **metadata,
                "parents": [folder_id],
            },
        }

    def _plan_one(self, item: dict) -> dict:
        record = self.state_store.get(
            item["folder_id"], item["pack_id"], item["source_id"]
        )
        if record:
            try:
                remote = self.api.get_file(record["file_id"])
            except DriveNotFoundError:
                return {
                    **item,
                    "action": "stale",
                    "reason": "mapped Drive file is missing; refusing to create a duplicate",
                    "file_id": record["file_id"],
                }
            if remote.get("trashed") is True:
                return {
                    **item,
                    "action": "stale",
                    "reason": "mapped Drive file is trashed; explicit reconciliation is required",
                    "file_id": record["file_id"],
                }
            if item["folder_id"] not in remote.get("parents", []):
                return {
                    **item,
                    "action": "conflict",
                    "reason": "mapped Drive file is no longer inside the selected folder",
                    "file_id": record["file_id"],
                }
            properties = remote.get("appProperties", {})
            if properties.get("openIeltsKey") != item["app_key"]:
                return {
                    **item,
                    "action": "conflict",
                    "reason": "Drive appProperties no longer match the private mapping",
                    "file_id": record["file_id"],
                }
            remote_md5 = remote.get("md5Checksum")
            remote_digest = properties.get("openIeltsSha256")
            if (
                remote_digest == item["sha256"]
                and remote_md5 == item["md5_checksum"]
            ):
                if (
                    properties.get("openIeltsVersion") != item["version"]
                    or properties.get("openIeltsReleaseTag") != item["release_tag"]
                ):
                    action = "metadata_update"
                elif (
                    record["version"] == item["version"]
                    and record["sha256"] == item["sha256"]
                ):
                    action = "unchanged"
                else:
                    action = "adopt"
                return {
                    **item,
                    "action": action,
                    "reason": "remote bytes match the requested source digest",
                    "file_id": record["file_id"],
                    "remote": remote,
                }
            if remote_md5 != record.get("md5_checksum"):
                return {
                    **item,
                    "action": "conflict",
                    "reason": "Drive file changed outside this publisher; refusing to overwrite",
                    "file_id": record["file_id"],
                }
            if record["version"] == item["version"]:
                return {
                    **item,
                    "action": "conflict",
                    "reason": "content changed without a Pack version change",
                    "file_id": record["file_id"],
                }
            if remote_digest == record["sha256"]:
                return {
                    **item,
                    "action": "update",
                    "reason": "new Pack version; existing Drive file is unchanged externally",
                    "file_id": record["file_id"],
                }
            return {
                **item,
                "action": "conflict",
                "reason": "remote Drive metadata drifted from the last synchronized version",
                "file_id": record["file_id"],
            }

        matches = self.api.list_files_by_key(
            item["folder_id"], item["app_key"]
        )
        if len(matches) > 1:
            return {
                **item,
                "action": "conflict",
                "reason": "multiple Drive files match this stable source key",
            }
        if matches:
            remote = matches[0]
            properties = remote.get("appProperties", {})
            if (
                properties.get("openIeltsSha256") == item["sha256"]
                and remote.get("md5Checksum") == item["md5_checksum"]
                and item["folder_id"] in remote.get("parents", [])
            ):
                action = (
                    "metadata_update"
                    if (
                        properties.get("openIeltsVersion") != item["version"]
                        or properties.get("openIeltsReleaseTag") != item["release_tag"]
                    )
                    else "adopt"
                )
                return {
                    **item,
                    "action": action,
                    "reason": "matching app-managed file found; adopt its existing ID",
                    "file_id": remote["id"],
                    "remote": remote,
                }
            return {
                **item,
                "action": "conflict",
                "reason": "a file with this stable source key exists but its bytes do not match",
                "file_id": remote.get("id"),
            }
        return {
            **item,
            "action": "create",
            "reason": "no app-managed file exists for this stable source key",
        }

    def preview_sync(
        self,
        *,
        folder_id: str,
        pack_id: str,
        version: str,
        release_tag: str,
        assets: list[dict],
    ) -> list[dict]:
        folder_id = _safe_id(folder_id, "folder_id")
        pack_id = _safe_component(pack_id, "pack_id")
        version = _safe_component(version, "version")
        release_tag = _safe_component(release_tag, "release_tag")
        if not isinstance(assets, list) or not assets:
            raise ValueError("assets must be a non-empty list")
        plan = []
        seen = set()
        for asset in assets:
            try:
                item = self._prepare_asset(
                    folder_id, pack_id, version, release_tag, asset
                )
                if item["source_id"] in seen:
                    raise ValueError("source_id appears more than once in this sync")
                seen.add(item["source_id"])
                plan.append(self._plan_one(item))
            except (DriveSyncError, OSError, ValueError) as exc:
                plan.append(
                    {
                        "source_id": asset.get("source_id") if isinstance(asset, dict) else None,
                        "action": "failed",
                        "reason": str(exc),
                    }
                )
        return plan

    def _state_record(self, item: dict, remote: dict) -> dict:
        return {
            "folder_id": item["folder_id"],
            "pack_id": item["pack_id"],
            "source_id": item["source_id"],
            "file_id": remote["id"],
            "version": item["version"],
            "sha256": item["sha256"],
            "md5_checksum": remote.get("md5Checksum") or item["md5_checksum"],
            "head_revision_id": remote.get("headRevisionId"),
            "web_view_link": remote.get("webViewLink"),
            "name": remote.get("name") or item["name"],
            "mime_type": remote.get("mimeType") or item["mime_type"],
            "release_tag": item["release_tag"],
        }

    def bind_existing_file(
        self,
        *,
        folder_id: str,
        pack_id: str,
        source_id: str,
        file_id: str,
        verified_by_user: bool = False,
        authorized: bool = False,
    ) -> dict:
        """Recover a lost local mapping after the user verifies the Drive file."""

        if authorized is not True or verified_by_user is not True:
            raise DriveConsentRequiredError(
                "explicit authorization and user verification are required before "
                "binding an existing Drive file"
            )
        folder_id = _safe_id(folder_id, "folder_id")
        pack_id = _safe_component(pack_id, "pack_id")
        source_id = _safe_component(source_id, "source_id")
        file_id = _safe_id(file_id, "file_id")
        remote = self.api.get_file(file_id)
        key_material = f"{folder_id}|{pack_id}|{source_id}".encode("utf-8")
        expected_key = hashlib.sha256(key_material).hexdigest()
        properties = remote.get("appProperties", {})
        if (
            remote.get("trashed") is True
            or folder_id not in remote.get("parents", [])
            or properties.get("openIeltsKey") != expected_key
            or not remote.get("md5Checksum")
            or not properties.get("openIeltsSha256")
            or not properties.get("openIeltsVersion")
            or not properties.get("openIeltsReleaseTag")
        ):
            raise DriveConflictError(
                "Drive file metadata does not match the requested app-managed source identity"
            )
        self.state_store.put(
            {
                "folder_id": folder_id,
                "pack_id": pack_id,
                "source_id": source_id,
                "file_id": file_id,
                "version": properties["openIeltsVersion"],
                "sha256": properties["openIeltsSha256"],
                "md5_checksum": remote["md5Checksum"],
                "head_revision_id": remote.get("headRevisionId"),
                "web_view_link": remote.get("webViewLink"),
                "name": remote.get("name", ""),
                "mime_type": remote.get("mimeType", ""),
                "release_tag": properties["openIeltsReleaseTag"],
            }
        )
        return remote

    def sync_files(
        self,
        *,
        folder_id: str,
        pack_id: str,
        version: str,
        release_tag: str,
        assets: list[dict],
        dry_run: bool = True,
        authorized: bool = False,
    ) -> dict:
        plan = self.preview_sync(
            folder_id=folder_id,
            pack_id=pack_id,
            version=version,
            release_tag=release_tag,
            assets=assets,
        )
        if dry_run:
            return {
                "dry_run": True,
                "results": [
                    {
                        "source_id": item.get("source_id"),
                        "action": item.get("action"),
                        "reason": item.get("reason"),
                        "file_id": item.get("file_id"),
                        "name": item.get("name"),
                        "sha256": item.get("sha256"),
                    }
                    for item in plan
                ],
            }
        if authorized is not True:
            raise DriveConsentRequiredError(
                "explicit user authorization is required before writing to Google Drive"
            )

        results = []
        for item in plan:
            action = item.get("action")
            source_id = item.get("source_id")
            if action in {"failed", "conflict", "stale"}:
                results.append(
                    {
                        "source_id": source_id,
                        "status": action,
                        "reason": item.get("reason"),
                        "file_id": item.get("file_id"),
                    }
                )
                continue
            try:
                if action == "unchanged":
                    remote = item["remote"]
                    status = "unchanged"
                elif action == "adopt":
                    remote = item.get("remote") or self.api.get_file(item["file_id"])
                    status = "adopted"
                elif action in {"create", "update"}:
                    metadata = dict(item["metadata"])
                    if action == "update":
                        metadata.pop("parents", None)
                    remote = self.api.upload_file(
                        item["path"],
                        metadata=metadata,
                        mime_type=item["mime_type"],
                        file_id=item.get("file_id"),
                    )
                    if not remote.get("id"):
                        raise DriveSyncError("Drive upload response did not contain a file ID")
                    remote = self.api.get_file(remote["id"])
                    status = "created" if action == "create" else "updated"
                elif action == "metadata_update":
                    remote = self.api.update_metadata(
                        item["file_id"],
                        {
                            "name": item["name"],
                            "appProperties": item["metadata"]["appProperties"],
                        },
                    )
                    remote = self.api.get_file(item["file_id"])
                    status = "metadata_updated"
                else:
                    raise DriveSyncError(f"unknown Drive sync action: {action}")

                properties = remote.get("appProperties", {})
                if (
                    remote.get("md5Checksum") != item["md5_checksum"]
                    or properties.get("openIeltsSha256") != item["sha256"]
                    or item["folder_id"] not in remote.get("parents", [])
                ):
                    raise DriveConflictError(
                        "post-upload verification did not match the requested content and folder"
                    )
                self.state_store.put(self._state_record(item, remote))
                results.append(
                    {
                        "source_id": source_id,
                        "status": status,
                        "file_id": remote["id"],
                        "name": remote.get("name"),
                        "web_view_link": remote.get("webViewLink"),
                        "sha256": item["sha256"],
                        "version": item["version"],
                    }
                )
            except (DriveSyncError, OSError, ValueError) as exc:
                results.append(
                    {
                        "source_id": source_id,
                        "status": "failed",
                        "reason": str(exc),
                        "file_id": item.get("file_id"),
                    }
                )
        return {
            "dry_run": False,
            "results": results,
            "private_manifest": self.state_store.export_manifest(),
        }

