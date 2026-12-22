"""Optional client for Google's official Gemini Notebook (NotebookLM) API.

The public-preview API supports notebook/source management for personal Google
accounts. This adapter intentionally does not implement delete, notebook chat,
full-content export, Google Drive URL ingestion, or Studio artifact generation.
OAuth tokens are supplied by the caller and are never persisted or logged.
"""

from __future__ import annotations

import hashlib
import ipaddress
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

API_ROOT = "https://notebook.googleapis.com"
NOTEBOOK_SCOPE = "https://www.googleapis.com/auth/notebook"
READONLY_SCOPE = "https://www.googleapis.com/auth/notebook.readonly"
MAX_INLINE_BYTES = 1_000_000
MAX_UPLOAD_BYTES = 200 * 1024 * 1024
MAX_DISPLAY_NAME = 500
MAX_SOURCE_WORDS = 500_000

SUPPORTED_UPLOAD_TYPES = {
    "application/pdf",
    "application/vnd.openxmlformats-officedocument.wordprocessingml.document",
    "application/vnd.openxmlformats-officedocument.presentationml.presentation",
    "application/vnd.oasis.opendocument.text",
    "application/epub+zip",
    "application/rtf",
    "text/rtf",
    "application/x-hwp",
    "application/x-hwp-v5",
    "application/haansofthwp",
    "application/hwp+zip",
    "text/csv",
    "text/plain",
    "text/markdown",
    "application/x-ogg",
    "video/3gpp",
    "video/3gpp2",
    "image/avif",
    "image/bmp",
    "image/gif",
    "image/heic",
    "image/heif",
    "image/jp2",
    "image/jpeg",
    "image/png",
    "image/tiff",
    "image/vnd.microsoft.icon",
    "image/webp",
    "image/x-icon",
}
_UNAVAILABLE_SOURCE_STATES = {"FAILED", "DELETING"}


class NotebookLMApiError(RuntimeError):
    def __init__(self, message: str, *, status_code: int | None = None, reason: str = ""):
        super().__init__(message)
        self.status_code = status_code
        self.reason = reason


class NotebookLMAuthenticationError(NotebookLMApiError):
    pass


class NotebookLMEligibilityError(NotebookLMApiError):
    pass


class NotebookLMRateLimitError(NotebookLMApiError):
    pass


class NotebookLMNotFoundError(NotebookLMApiError):
    pass


class NotebookLMConflictError(NotebookLMApiError):
    pass


class NotebookLMConsentRequiredError(NotebookLMApiError):
    pass


class NotebookLMStateStoreRequiredError(NotebookLMApiError):
    pass


class NotebookLMUnsupportedOperationError(NotebookLMApiError):
    pass


class NotebookLMTransportError(NotebookLMApiError):
    pass


def _default_transport(method, url, headers, body, timeout):
    request = Request(url, data=body, headers=headers, method=method)
    try:
        with urlopen(request, timeout=timeout) as response:
            return response.status, response.headers, response.read()
    except HTTPError as exc:
        return exc.code, exc.headers, exc.read()


def _decode_json(payload: bytes) -> dict:
    if not payload:
        return {}
    try:
        value = json.loads(payload.decode("utf-8"))
    except (UnicodeDecodeError, json.JSONDecodeError):
        return {"_raw_error": "non-JSON response"}
    return value if isinstance(value, dict) else {"_value": value}


def _validate_resource_name(value: str, prefix: str, label: str) -> str:
    if (
        not isinstance(value, str)
        or not value.startswith(prefix)
        or "?" in value
        or "#" in value
        or any(part in {"", ".", ".."} for part in value.split("/"))
    ):
        raise ValueError(f"{label} must be a valid {prefix} resource name")
    return value


def _validate_notebook_name(value: str, label: str = "notebook name") -> str:
    name = _validate_resource_name(value, "notebooks/", label)
    if name.count("/") != 1:
        raise ValueError(f"{label} must be notebooks/{{notebook}}")
    return name


def _validate_public_https_url(value: str) -> str:
    if not isinstance(value, str):
        raise ValueError("web_url must be a public HTTPS URL")
    parsed = urlsplit(value)
    try:
        parsed.port
    except ValueError as exc:
        raise ValueError("web_url must contain a valid port") from exc
    if (
        parsed.scheme != "https"
        or not parsed.hostname
        or parsed.username is not None
        or parsed.password is not None
        or parsed.fragment
    ):
        raise ValueError("web_url must be a public HTTPS URL without embedded credentials or fragments")
    host = parsed.hostname.lower().rstrip(".")
    if host == "localhost" or host.endswith((".localhost", ".local")):
        raise ValueError("web_url must use a publicly reachable host")
    try:
        address = ipaddress.ip_address(host)
    except ValueError:
        pass
    else:
        if not address.is_global:
            raise ValueError("web_url must not target a private or non-public IP address")
    return host


def _read_upload_file(path: Path) -> bytes:
    if path.is_symlink() or not path.is_file():
        raise ValueError("upload file must exist and be a regular non-symlink file")
    size = path.stat().st_size
    if size <= 0 or size > MAX_UPLOAD_BYTES:
        raise ValueError("upload file must be between 1 byte and 200 MiB")
    with path.open("rb") as handle:
        content = handle.read(MAX_UPLOAD_BYTES + 1)
    if not content or len(content) > MAX_UPLOAD_BYTES:
        raise ValueError("upload file must be between 1 byte and 200 MiB")
    return content


def _safe_display_name(value: str) -> str:
    if not isinstance(value, str) or not value.strip():
        raise ValueError("display_name is required")
    value = value.strip()
    if len(value) > MAX_DISPLAY_NAME:
        raise ValueError(f"display_name must be at most {MAX_DISPLAY_NAME} characters")
    return value


def _retry_info_seconds(error_payload: dict, response_headers) -> float | None:
    response_headers = response_headers or {}
    retry_after = response_headers.get("Retry-After") or response_headers.get("retry-after")
    if retry_after:
        try:
            return max(0.0, float(retry_after))
        except ValueError:
            pass
    error = error_payload.get("error", {})
    for detail in error.get("details", []) if isinstance(error, dict) else []:
        if not isinstance(detail, dict):
            continue
        if str(detail.get("@type", "")).endswith("google.rpc.RetryInfo"):
            value = str(detail.get("retryDelay", ""))
            if value.endswith("s"):
                try:
                    return max(0.0, float(value[:-1]))
                except ValueError:
                    return None
    return None


class NotebookLMStateStore:
    """User-controlled local index of remote IDs and source digests, never tokens."""

    def __init__(self, path: str | Path):
        self.path = Path(path).expanduser()

    def _read(self) -> dict:
        if self.path.is_symlink():
            raise NotebookLMApiError("private NotebookLM state must not be a symlink")
        if not self.path.exists():
            return {"schema_version": 1, "notebooks": {}, "sources": {}}
        try:
            os.chmod(self.path, 0o600)
            value = json.loads(self.path.read_text(encoding="utf-8"))
        except (OSError, json.JSONDecodeError) as exc:
            raise NotebookLMApiError(f"unable to read private NotebookLM state: {exc}") from exc
        if (
            not isinstance(value, dict)
            or value.get("schema_version") != 1
            or not isinstance(value.get("notebooks"), dict)
            or not isinstance(value.get("sources"), dict)
        ):
            raise NotebookLMApiError("private NotebookLM state has an unsupported schema")
        return value

    def _write(self, value: dict) -> None:
        self.path.parent.mkdir(parents=True, exist_ok=True)
        descriptor, temporary_name = tempfile.mkstemp(
            prefix=".notebooklm-state-", dir=self.path.parent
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
                os.unlink(temporary_name)
            except OSError:
                pass
            raise

    def get_notebook(self, key: str) -> dict | None:
        return self._read()["notebooks"].get(key)

    def put_notebook(self, key: str, notebook: dict) -> None:
        state = self._read()
        state["notebooks"][key] = {
            "name": notebook["name"],
            "display_name": notebook.get("display_name") or notebook.get("displayName"),
            "recorded_at_utc": datetime.now(timezone.utc).isoformat(),
        }
        self._write(state)

    def clear_notebook(self, key: str) -> None:
        state = self._read()
        state["notebooks"].pop(key, None)
        self._write(state)

    def get_source(self, parent: str, digest: str) -> dict | None:
        return self._read()["sources"].get(f"{parent}|{digest}")

    def find_source_name_conflict(
        self, parent: str, display_name: str, digest: str
    ) -> dict | None:
        for record in self._read()["sources"].values():
            if (
                record.get("parent") == parent
                and str(record.get("display_name", "")).casefold()
                == display_name.casefold()
                and record.get("digest") != digest
            ):
                return record
        return None

    def put_source(
        self, parent: str, digest: str, source: dict, display_name: str, mime_type: str
    ) -> None:
        state = self._read()
        state["sources"][f"{parent}|{digest}"] = {
            "parent": parent,
            "digest": digest,
            "name": source["name"],
            "display_name": display_name,
            "mime_type": mime_type,
            "recorded_at_utc": datetime.now(timezone.utc).isoformat(),
        }
        self._write(state)

    def clear_source(self, parent: str, digest: str) -> None:
        state = self._read()
        state["sources"].pop(f"{parent}|{digest}", None)
        self._write(state)


class GeminiNotebookApi:
    """OAuth-injected, optional client for the personal Gemini Notebook API."""

    def __init__(
        self,
        token_provider: Callable[[], str],
        *,
        quota_project_id: str | None = None,
        transport=None,
        timeout: float = 30.0,
        max_retries: int = 3,
        backoff_base: float = 0.5,
        sleep: Callable[[float], None] = time.sleep,
        jitter: Callable[[], float] = random.random,
        state_store: NotebookLMStateStore | None = None,
    ):
        if not callable(token_provider):
            raise ValueError("token_provider must be callable")
        if quota_project_id is not None and (
            not isinstance(quota_project_id, str) or not quota_project_id.strip()
        ):
            raise ValueError("quota_project_id must be non-empty text when supplied")
        if type(max_retries) is not int or not 0 <= max_retries <= 8:
            raise ValueError("max_retries must be between 0 and 8")
        if not 0 < timeout <= 300 or not 0 < backoff_base <= 30:
            raise ValueError("timeout and backoff_base are outside supported bounds")
        self._token_provider = token_provider
        self.quota_project_id = quota_project_id
        self.transport = transport or _default_transport
        self.timeout = timeout
        self.max_retries = max_retries
        self.backoff_base = backoff_base
        self.sleep = sleep
        self.jitter = jitter
        self.state_store = state_store

    @staticmethod
    def capabilities() -> dict:
        return {
            "product": "gemini-notebook-personal-public-preview",
            "account_eligibility": {
                "personal_google_accounts": True,
                "google_workspace_accounts": False,
                "first_sign_in_required": True,
            },
            "auth": {
                "oauth_scope": NOTEBOOK_SCOPE,
                "readonly_scope": READONLY_SCOPE,
                "api_keys_supported": False,
            },
            "supported": [
                "list_notebooks",
                "create_notebook",
                "get_notebook",
                "update_notebook_display_name",
                "list_sources",
                "create_web_or_text_source",
                "upload_file_source",
                "get_source_status",
            ],
            "unsupported": [
                "delete_notebook",
                "delete_source",
                "query_notebook",
                "read_full_notebook_content",
                "add_google_drive_url_source",
                "generate_studio_artifacts",
            ],
            "limits": {
                "inline_text_bytes": MAX_INLINE_BYTES,
                "uploaded_file_bytes": MAX_UPLOAD_BYTES,
                "display_name_characters": MAX_DISPLAY_NAME,
                "source_words": MAX_SOURCE_WORDS,
                "project_read_write_rpm": 100,
                "per_user_create_source_rpm": 20,
                "per_user_uploads_per_minute": 20,
                "per_user_other_methods_rpm": 60,
            },
        }

    @staticmethod
    def _require_authorized(authorized: bool) -> None:
        if authorized is not True:
            raise NotebookLMConsentRequiredError(
                "explicit user authorization is required before creating or "
                "uploading NotebookLM data"
            )

    def _url(self, path: str) -> str:
        path_part, separator, query = path.partition("?")
        url = API_ROOT + "/" + quote(path_part.lstrip("/"), safe="/:")
        return url + (separator + query if separator else "")

    def _headers(self, extra: dict | None = None) -> dict:
        token = self._token_provider()
        if not isinstance(token, str) or not token.strip():
            raise NotebookLMAuthenticationError("OAuth token provider returned no access token")
        headers = {
            "Authorization": "Bearer " + token,
            "Accept": "application/json",
        }
        if self.quota_project_id:
            headers["x-goog-user-project"] = self.quota_project_id
        if extra:
            headers.update(extra)
        return headers

    def _request(
        self,
        method: str,
        path: str,
        *,
        body: bytes | None = None,
        headers: dict | None = None,
    ) -> dict:
        last_transport_error = None
        for attempt in range(self.max_retries + 1):
            request_headers = self._headers(headers)
            try:
                status, response_headers, raw = self.transport(
                    method, self._url(path), request_headers, body, self.timeout
                )
            except (URLError, TimeoutError, OSError) as exc:
                last_transport_error = exc
                # A POST may have succeeded before a connection failed. Never
                # replay a non-idempotent create/upload on an ambiguous transport
                # error; callers can reconcile by source name and private digest.
                if method in {"GET", "PATCH"} and attempt < self.max_retries:
                    delay = self.backoff_base * (2**attempt) * (0.5 + self.jitter())
                    self.sleep(delay)
                    continue
                raise NotebookLMTransportError(
                    "NotebookLM API transport failed; non-idempotent writes were not replayed"
                ) from exc

            payload = _decode_json(raw)
            if 200 <= status < 300:
                return payload

            error = payload.get("error", {})
            reason = str(error.get("status") or error.get("code") or "")
            message = str(error.get("message") or "NotebookLM API request failed")
            details = error.get("details", []) if isinstance(error, dict) else []
            detail_reasons = [
                str(detail.get("reason"))
                for detail in details
                if isinstance(detail, dict) and detail.get("reason")
            ]
            if any(
                "WORKSPACE_ACCOUNT_NOT_SUPPORTED" in value
                for value in [reason, message, *detail_reasons]
            ):
                raise NotebookLMEligibilityError(
                    "the official personal API preview does not support Google Workspace accounts",
                    status_code=status,
                    reason=reason,
                )
            if status in {401, 403}:
                raise NotebookLMAuthenticationError(
                    "NotebookLM API authorization failed; check OAuth scope, "
                    "account eligibility, and quota project",
                    status_code=status,
                    reason=reason,
                )
            if status == 404 and "Account not found for user" in message:
                raise NotebookLMEligibilityError(
                    "sign in to Gemini Notebook once with the personal Google "
                    "account before using the API",
                    status_code=status,
                    reason=reason,
                )
            if status == 404:
                raise NotebookLMNotFoundError(
                    "NotebookLM resource was not found",
                    status_code=status,
                    reason=reason,
                )
            if status == 409:
                raise NotebookLMConflictError(
                    "NotebookLM API reported a resource conflict",
                    status_code=status,
                    reason=reason,
                )
            if status == 429 or 500 <= status <= 599:
                retry_is_safe = method in {"GET", "PATCH"} or status == 429
                if retry_is_safe and attempt < self.max_retries:
                    server_delay = _retry_info_seconds(payload, response_headers)
                    exponential = self.backoff_base * (2**attempt)
                    delay = max(
                        server_delay or 0.0,
                        exponential * (0.5 + self.jitter()),
                    )
                    self.sleep(delay)
                    continue
                if status == 429:
                    raise NotebookLMRateLimitError(
                        "NotebookLM API rate limit remained after bounded retries",
                        status_code=status,
                        reason=reason,
                    )
            raise NotebookLMApiError(
                f"NotebookLM API request failed ({status}): {message}",
                status_code=status,
                reason=reason,
            )

        raise NotebookLMTransportError(
            "NotebookLM API transport failed after bounded retries"
        ) from last_transport_error

    def _json_request(self, method: str, path: str, payload: dict | None = None) -> dict:
        body = None if payload is None else json.dumps(payload).encode("utf-8")
        headers = {"Content-Type": "application/json"} if body is not None else None
        return self._request(method, path, body=body, headers=headers)

    def list_notebooks(
        self,
        *,
        page_size: int = 50,
        page_token: str | None = None,
        filter: str | None = None,
    ) -> dict:
        if type(page_size) is not int or not 1 <= page_size <= 100:
            raise ValueError("page_size must be between 1 and 100")
        params = {"pageSize": page_size}
        if page_token:
            params["pageToken"] = page_token
        if filter:
            if filter not in {
                "notebook.is_owner = true",
                "notebook.is_owner = false",
            }:
                raise ValueError("unsupported Notebook list filter")
            params["filter"] = filter
        return self._json_request("GET", "v1/notebooks?" + urlencode(params))

    def list_all_notebooks(self, *, page_size: int = 100) -> list[dict]:
        notebooks = []
        page_token = None
        seen_tokens = set()
        for _ in range(1000):
            page = self.list_notebooks(page_size=page_size, page_token=page_token)
            notebooks.extend(page.get("notebooks", []))
            page_token = page.get("nextPageToken")
            if not page_token:
                return notebooks
            if page_token in seen_tokens:
                raise NotebookLMApiError("Notebook pagination returned a repeated page token")
            seen_tokens.add(page_token)
        raise NotebookLMApiError("Notebook pagination exceeded the bounded page limit")

    def create_notebook(self, display_name: str, *, authorized: bool = False) -> dict:
        self._require_authorized(authorized)
        return self._json_request(
            "POST",
            "v1/notebooks",
            {"displayName": _safe_display_name(display_name)},
        )

    def create_notebook_once(
        self, key: str, display_name: str, *, authorized: bool = False
    ) -> tuple[dict, bool]:
        self._require_authorized(authorized)
        if self.state_store is None:
            raise NotebookLMStateStoreRequiredError(
                "create_notebook_once requires a user-controlled private state store"
            )
        if not isinstance(key, str) or not key.strip():
            raise ValueError("notebook state key is required")
        display_name = _safe_display_name(display_name)
        existing = self.state_store.get_notebook(key)
        if existing:
            if existing.get("display_name") != display_name.strip():
                raise NotebookLMConflictError(
                    "this private notebook key is already mapped to a different display name"
                )
            try:
                return self.get_notebook(existing["name"]), False
            except NotebookLMNotFoundError:
                self.state_store.clear_notebook(key)
        matching = [
            item
            for item in self.list_all_notebooks()
            if str(item.get("display_name") or item.get("displayName") or "").casefold()
            == display_name.strip().casefold()
        ]
        if matching:
            raise NotebookLMConflictError(
                "a Notebook with this display name already exists but has no "
                "private state mapping; bind it explicitly instead of creating a duplicate"
            )
        notebook = self.create_notebook(display_name, authorized=True)
        if not isinstance(notebook.get("name"), str):
            raise NotebookLMApiError("CreateNotebook response did not contain a resource name")
        self.state_store.put_notebook(key, notebook)
        return notebook, True

    def bind_existing_notebook(
        self, key: str, name: str, *, authorized: bool = False
    ) -> dict:
        self._require_authorized(authorized)
        if self.state_store is None:
            raise NotebookLMStateStoreRequiredError(
                "binding a Notebook requires a user-controlled private state store"
            )
        if not isinstance(key, str) or not key.strip():
            raise ValueError("notebook state key is required")
        notebook = self.get_notebook(name)
        self.state_store.put_notebook(key, notebook)
        return notebook

    def get_notebook(self, name: str) -> dict:
        name = _validate_notebook_name(name, "notebook name")
        return self._json_request("GET", "v1/" + name)

    def update_notebook_display_name(
        self, name: str, display_name: str, *, authorized: bool = False
    ) -> dict:
        self._require_authorized(authorized)
        name = _validate_resource_name(name, "notebooks/", "notebook name")
        query = urlencode({"updateMask": "displayName"})
        return self._json_request(
            "PATCH",
            "v1/" + name + "?" + query,
            {"name": name, "displayName": _safe_display_name(display_name)},
        )

    def list_sources(
        self,
        parent: str,
        *,
        page_size: int = 50,
        page_token: str | None = None,
    ) -> dict:
        parent = _validate_resource_name(parent, "notebooks/", "notebook parent")
        if parent.count("/") != 1:
            raise ValueError("parent must be notebooks/{notebook}")
        if type(page_size) is not int or not 1 <= page_size <= 100:
            raise ValueError("page_size must be between 1 and 100")
        params = {"pageSize": page_size}
        if page_token:
            params["pageToken"] = page_token
        return self._json_request(
            "GET", "v1/" + parent + "/sources?" + urlencode(params)
        )

    def list_all_sources(self, parent: str, *, page_size: int = 100) -> list[dict]:
        sources = []
        page_token = None
        seen_tokens = set()
        for _ in range(1000):
            page = self.list_sources(parent, page_size=page_size, page_token=page_token)
            sources.extend(page.get("sources", []))
            page_token = page.get("nextPageToken")
            if not page_token:
                return sources
            if page_token in seen_tokens:
                raise NotebookLMApiError("Source pagination returned a repeated page token")
            seen_tokens.add(page_token)
        raise NotebookLMApiError("Source pagination exceeded the bounded page limit")

    def get_source(self, name: str) -> dict:
        name = _validate_resource_name(name, "notebooks/", "source name")
        if name.count("/") != 3 or name.split("/")[2] != "sources":
            raise ValueError("source name must be notebooks/{notebook}/sources/{source}")
        return self._json_request("GET", "v1/" + name)

    def create_source(
        self,
        parent: str,
        *,
        display_name: str,
        web_url: str | None = None,
        text_content: str | None = None,
        mime_type: str | None = None,
        authorized: bool = False,
    ) -> dict:
        self._require_authorized(authorized)
        parent = _validate_resource_name(parent, "notebooks/", "notebook parent")
        if parent.count("/") != 1:
            raise ValueError("parent must be notebooks/{notebook}")
        if (web_url is None) == (text_content is None):
            raise ValueError("provide exactly one of web_url or text_content")
        payload = {"display_name": _safe_display_name(display_name)}
        if web_url is not None:
            host = _validate_public_https_url(web_url)
            if mime_type is not None:
                raise ValueError("mime_type applies only to text_content sources")
            if host in {
                "drive.google.com",
                "docs.google.com",
                "drive.usercontent.google.com",
            }:
                raise NotebookLMUnsupportedOperationError(
                    "Google Drive URLs are not supported as personal API sources; "
                    "use the separate Drive workflow"
                )
            payload["webContent"] = {"url": web_url}
        else:
            if not isinstance(text_content, str) or not text_content.strip():
                raise ValueError("text_content must be non-empty text")
            encoded = text_content.encode("utf-8")
            if len(encoded) > MAX_INLINE_BYTES:
                raise ValueError("inline text source exceeds the official 1 MB limit")
            if len(text_content.split()) > MAX_SOURCE_WORDS:
                raise ValueError("text source exceeds the official word limit")
            if mime_type is not None and mime_type not in {
                "text/plain",
                "text/markdown",
            }:
                raise ValueError("text sources support only text/plain or text/markdown")
            payload["textContent"] = {"content": text_content}
            if mime_type:
                payload["mimeType"] = mime_type
        response = self._json_request(
            "POST", "v1/" + parent + "/sources", payload
        )
        return response.get("source", response)

    def _upload_source_bytes(
        self,
        parent: str,
        content: bytes,
        *,
        display_name: str,
        mime_type: str,
    ) -> dict:
        boundary = "gemini-notebook-" + uuid.uuid4().hex
        metadata = json.dumps(
            {"source": {"displayName": _safe_display_name(display_name)}}
        ).encode("utf-8")
        body = (
            b"--" + boundary.encode("ascii") + b"\r\n"
            b"Content-Type: application/json; charset=UTF-8\r\n\r\n"
            + metadata
            + b"\r\n--"
            + boundary.encode("ascii")
            + b"\r\nContent-Type: "
            + mime_type.encode("ascii")
            + b"\r\n\r\n"
            + content
            + b"\r\n--"
            + boundary.encode("ascii")
            + b"--\r\n"
        )
        response = self._request(
            "POST",
            "upload/v1/" + parent + "/sources:upload?uploadType=multipart",
            body=body,
            headers={"Content-Type": f"multipart/related; boundary={boundary}"},
        )
        return response.get("source", response)

    def upload_source(
        self,
        parent: str,
        file_path: str | Path,
        *,
        display_name: str | None = None,
        mime_type: str | None = None,
        authorized: bool = False,
    ) -> dict:
        self._require_authorized(authorized)
        parent = _validate_resource_name(parent, "notebooks/", "notebook parent")
        if parent.count("/") != 1:
            raise ValueError("parent must be notebooks/{notebook}")
        path = Path(file_path).expanduser()
        file_bytes = _read_upload_file(path)
        selected_mime = mime_type or mimetypes.guess_type(path.name)[0]
        if selected_mime not in SUPPORTED_UPLOAD_TYPES and not (
            isinstance(selected_mime, str) and selected_mime.startswith("audio/")
        ):
            raise ValueError("file type is not in the official NotebookLM upload allowlist")
        return self._upload_source_bytes(
            parent,
            file_bytes,
            display_name=display_name or path.name,
            mime_type=selected_mime,
        )

    def add_source_once(
        self,
        parent: str,
        *,
        display_name: str,
        web_url: str | None = None,
        text_content: str | None = None,
        file_path: str | Path | None = None,
        mime_type: str | None = None,
        authorized: bool = False,
    ) -> tuple[dict, bool]:
        self._require_authorized(authorized)
        if self.state_store is None:
            raise NotebookLMStateStoreRequiredError(
                "add_source_once requires a user-controlled private state store"
            )
        parent = _validate_resource_name(parent, "notebooks/", "notebook parent")
        if parent.count("/") != 1:
            raise ValueError("parent must be notebooks/{notebook}")
        provided = sum(value is not None for value in (web_url, text_content, file_path))
        if provided != 1:
            raise ValueError("provide exactly one of web_url, text_content, or file_path")
        display_name = _safe_display_name(display_name)
        file_bytes = None
        if web_url is not None:
            if not isinstance(web_url, str):
                raise ValueError("web_url must be a public HTTPS URL")
            if mime_type is not None:
                raise ValueError("mime_type applies only to text_content sources")
            parsed_url = urlsplit(web_url)
            if parsed_url.scheme != "https" or not parsed_url.hostname:
                raise ValueError("web_url must be a public HTTPS URL")
            host = parsed_url.hostname.lower()
            if host in {"drive.google.com", "docs.google.com", "drive.usercontent.google.com"}:
                raise NotebookLMUnsupportedOperationError(
                    "Google Drive URLs are not supported by the personal NotebookLM API"
                )
            digest_source = "web:" + web_url
            selected_mime = "text/html"
        elif text_content is not None:
            if not isinstance(text_content, str) or not text_content.strip():
                raise ValueError("text_content must be non-empty text")
            encoded = text_content.encode("utf-8")
            if len(encoded) > MAX_INLINE_BYTES:
                raise ValueError("inline text source exceeds the official 1 MB limit")
            if len(text_content.split()) > MAX_SOURCE_WORDS:
                raise ValueError("text source exceeds the official word limit")
            if mime_type is not None and mime_type not in {"text/plain", "text/markdown"}:
                raise ValueError("text sources support only text/plain or text/markdown")
            selected_mime = mime_type or "text/markdown"
            digest_source = selected_mime + ":" + text_content
        else:
            path = Path(file_path).expanduser()
            file_bytes = _read_upload_file(path)
            selected_mime = mime_type or mimetypes.guess_type(path.name)[0]
            if selected_mime not in SUPPORTED_UPLOAD_TYPES and not (
                isinstance(selected_mime, str)
                and selected_mime.startswith("audio/")
            ):
                raise ValueError("file type is not in the official NotebookLM upload allowlist")
            digest_source = selected_mime + ":" + hashlib.sha256(file_bytes).hexdigest()

        digest = hashlib.sha256(digest_source.encode("utf-8")).hexdigest()
        existing = self.state_store.get_source(parent, digest)
        if existing:
            if existing.get("display_name") != display_name:
                raise NotebookLMConflictError(
                    "this source digest is already mapped to a different display name"
                )
            try:
                source = self.get_source(existing["name"])
            except NotebookLMNotFoundError:
                self.state_store.clear_source(parent, digest)
            else:
                if source.get("state") in _UNAVAILABLE_SOURCE_STATES:
                    raise NotebookLMConflictError(
                        "the mapped NotebookLM source is not usable; create a new "
                        "versioned Notebook instead of accumulating duplicates"
                    )
                return source, False

        conflict = self.state_store.find_source_name_conflict(
            parent, display_name, digest
        )
        if conflict:
            raise NotebookLMConflictError(
                "this display name is already mapped to different content; the API "
                "cannot delete or replace the old source, so use a new versioned Notebook"
            )
        remote_matches = [
            item
            for item in self.list_all_sources(parent)
            if str(item.get("display_name") or item.get("displayName") or "").casefold()
            == display_name.casefold()
        ]
        if remote_matches:
            raise NotebookLMConflictError(
                "a source with this display name already exists without a matching "
                "private digest mapping; refusing to append a possible duplicate"
            )

        if web_url is not None:
            source = self.create_source(
                parent,
                display_name=display_name,
                web_url=web_url,
                authorized=True,
            )
        elif text_content is not None:
            source = self.create_source(
                parent,
                display_name=display_name,
                text_content=text_content,
                mime_type=selected_mime,
                authorized=True,
            )
        else:
            source = self._upload_source_bytes(
                parent,
                file_bytes,
                display_name=display_name,
                mime_type=selected_mime,
            )
        if not isinstance(source.get("name"), str):
            raise NotebookLMApiError("source creation response did not contain a resource name")
        self.state_store.put_source(
            parent, digest, source, display_name, selected_mime
        )
        return source, True

    def bind_existing_source(
        self,
        parent: str,
        source_name: str,
        *,
        digest: str,
        display_name: str,
        mime_type: str,
        verified_by_user: bool = False,
        authorized: bool = False,
    ) -> dict:
        """Reconcile an ambiguous prior write after the user checks the remote source."""

        self._require_authorized(authorized)
        if verified_by_user is not True:
            raise NotebookLMConsentRequiredError(
                "verify the remote source content in NotebookLM before binding its "
                "ID to a local digest"
            )
        if self.state_store is None:
            raise NotebookLMStateStoreRequiredError(
                "binding a source requires a user-controlled private state store"
            )
        parent = _validate_resource_name(parent, "notebooks/", "notebook parent")
        source_name = _validate_resource_name(source_name, "notebooks/", "source name")
        if not source_name.startswith(parent + "/sources/"):
            raise ValueError("source_name must belong to parent")
        if (
            not isinstance(digest, str)
            or len(digest) != 64
            or any(character not in "0123456789abcdef" for character in digest)
        ):
            raise ValueError("digest must be a lowercase SHA-256 hex string")
        display_name = _safe_display_name(display_name)
        source = self.get_source(source_name)
        remote_name = source.get("display_name") or source.get("displayName")
        if remote_name != display_name:
            raise NotebookLMConflictError(
                "remote source display name does not match the requested reconciliation"
            )
        self.state_store.put_source(
            parent, digest, source, display_name, mime_type
        )
        return source

    def wait_for_source(
        self,
        name: str,
        *,
        timeout_seconds: float = 120.0,
        initial_delay_seconds: float = 2.0,
        maximum_delay_seconds: float = 10.0,
        monotonic: Callable[[], float] = time.monotonic,
    ) -> dict:
        if not 0 < timeout_seconds <= 1800:
            raise ValueError("timeout_seconds must be between 0 and 1800")
        if not 0 < initial_delay_seconds <= maximum_delay_seconds <= 60:
            raise ValueError("source polling delays are outside supported bounds")
        deadline = monotonic() + timeout_seconds
        delay = initial_delay_seconds
        while True:
            source = self.get_source(name)
            state = source.get("state")
            if state in {"ACTIVE", "FAILED"}:
                return source
            if state == "DELETING":
                raise NotebookLMConflictError("NotebookLM source is being deleted")
            remaining = deadline - monotonic()
            if remaining <= 0:
                raise TimeoutError("NotebookLM source remained PROCESSING past the bounded timeout")
            self.sleep(min(delay, remaining))
            delay = min(delay * 1.5, maximum_delay_seconds)

