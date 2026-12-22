import hashlib
import json
import tempfile
import unittest
from urllib.error import URLError
from pathlib import Path
from unittest.mock import patch

from scripts.notebooklm.drive_sync import (
    DRIVE_FILE_SCOPE,
    DriveConsentRequiredError,
    DriveSyncError,
    DriveSyncPublisher,
    DriveSyncStateStore,
    GoogleDriveApi,
)


def response(status=200, payload=None, headers=None):
    return status, headers or {}, json.dumps(payload or {}).encode("utf-8")


class FakeTransport:
    def __init__(self, *responses):
        self.responses = list(responses)
        self.calls = []

    def __call__(self, method, url, headers, body, timeout):
        self.calls.append(
            {
                "method": method,
                "url": url,
                "headers": dict(headers),
                "body": body,
                "timeout": timeout,
            }
        )
        if not self.responses:
            raise AssertionError("unexpected HTTP request")
        response = self.responses.pop(0)
        if isinstance(response, BaseException):
            raise response
        return response


class FakeDriveApi:
    def __init__(self):
        self.files = {}
        self.uploads = []
        self.metadata_updates = []
        self.next_id = 1
        self.fail_source_id = None

    def get_file(self, file_id):
        if file_id not in self.files:
            from scripts.notebooklm.drive_sync import DriveNotFoundError

            raise DriveNotFoundError("missing")
        return dict(self.files[file_id])

    def list_files_by_key(self, folder_id, app_key):
        return [
            dict(item)
            for item in self.files.values()
            if folder_id in item.get("parents", [])
            and item.get("appProperties", {}).get("openIeltsKey") == app_key
        ]

    def upload_file(self, path, *, metadata, mime_type, file_id=None):
        source_id = metadata["appProperties"]["openIeltsSourceId"]
        if source_id == self.fail_source_id:
            raise OSError("simulated partial failure")
        content = Path(path).read_bytes()
        md5 = hashlib.md5(content, usedforsecurity=False).hexdigest()
        if file_id:
            record = self.files[file_id]
        else:
            file_id = f"drive-file-{self.next_id}"
            self.next_id += 1
            record = {"id": file_id, "parents": metadata.get("parents", [])}
        record.update(
            {
                "name": metadata["name"],
                "mimeType": mime_type,
                "appProperties": dict(metadata["appProperties"]),
                "md5Checksum": md5,
                "headRevisionId": f"revision-{len(self.uploads) + 1}",
                "webViewLink": f"https://drive.google.com/file/d/{file_id}/view",
                "trashed": False,
            }
        )
        self.files[file_id] = record
        self.uploads.append(file_id)
        return dict(record)

    def update_metadata(self, file_id, metadata):
        record = self.files[file_id]
        record.update(metadata)
        self.metadata_updates.append(file_id)
        return dict(record)


class DriveSyncTests(unittest.TestCase):
    def make_asset(self, directory, source_id="SRC-001", content=b"%PDF test"):
        path = Path(directory) / f"{source_id}.pdf"
        path.write_bytes(content)
        return {
            "source_id": source_id,
            "file_path": path,
            "display_name": f"{source_id}.pdf",
            "mime_type": "application/pdf",
        }

    def make_publisher(self, temporary, api=None):
        fake_api = api or FakeDriveApi()
        store = DriveSyncStateStore(Path(temporary) / "private" / "drive-state.json")
        return DriveSyncPublisher(fake_api, store), fake_api, store

    def sync_args(self, assets, version="1.0.0"):
        return {
            "folder_id": "selected-folder-id",
            "pack_id": "writing",
            "version": version,
            "release_tag": f"notebooklm-writing-v{version}",
            "assets": assets,
        }

    def test_drive_file_scope_is_least_privilege(self):
        self.assertEqual(
            DRIVE_FILE_SCOPE,
            "https://www.googleapis.com/auth/drive.file",
        )
        self.assertNotIn("auth/drive\"", DRIVE_FILE_SCOPE)

    def test_preview_is_read_only_and_requires_no_write_authorization(self):
        with tempfile.TemporaryDirectory() as temporary:
            asset = self.make_asset(temporary)
            publisher, api, _store = self.make_publisher(temporary)
            result = publisher.sync_files(**self.sync_args([asset]), dry_run=True)
            self.assertTrue(result["dry_run"])
            self.assertEqual(result["results"][0]["action"], "create")
            self.assertEqual(api.uploads, [])

    def test_create_requires_authorization_then_is_idempotent(self):
        with tempfile.TemporaryDirectory() as temporary:
            asset = self.make_asset(temporary)
            publisher, api, store = self.make_publisher(temporary)
            with self.assertRaises(DriveConsentRequiredError):
                publisher.sync_files(
                    **self.sync_args([asset]),
                    dry_run=False,
                    authorized=False,
                )
            first = publisher.sync_files(
                **self.sync_args([asset]),
                dry_run=False,
                authorized=True,
            )
            second = publisher.sync_files(
                **self.sync_args([asset]),
                dry_run=False,
                authorized=True,
            )
            self.assertEqual(first["results"][0]["status"], "created")
            self.assertEqual(second["results"][0]["status"], "unchanged")
            self.assertEqual(len(api.uploads), 1)
            manifest = store.export_manifest()
            self.assertEqual(manifest["files"][0]["file_id"], "drive-file-1")
            state_text = store.path.read_text(encoding="utf-8")
            self.assertNotIn("private-access-token", state_text)
            self.assertEqual(store.path.stat().st_mode & 0o777, 0o600)

    def test_new_pack_version_updates_the_same_drive_file_id(self):
        with tempfile.TemporaryDirectory() as temporary:
            asset_v1 = self.make_asset(temporary, content=b"%PDF version one")
            publisher, api, store = self.make_publisher(temporary)
            publisher.sync_files(
                **self.sync_args([asset_v1], "1.0.0"),
                dry_run=False,
                authorized=True,
            )
            file_id = next(iter(api.files))
            asset_v2 = self.make_asset(temporary, content=b"%PDF version two")
            result = publisher.sync_files(
                **self.sync_args([asset_v2], "1.1.0"),
                dry_run=False,
                authorized=True,
            )
            self.assertEqual(result["results"][0]["status"], "updated")
            self.assertEqual(next(iter(api.files)), file_id)
            self.assertEqual(api.uploads, [file_id, file_id])
            history = store.export_manifest()["files"][0]["history"]
            self.assertEqual(history[0]["version"], "1.0.0")
            self.assertEqual(history[0]["head_revision_id"], "revision-1")

    def test_same_version_content_change_is_blocked(self):
        with tempfile.TemporaryDirectory() as temporary:
            publisher, api, _store = self.make_publisher(temporary)
            asset_v1 = self.make_asset(temporary, content=b"%PDF one")
            publisher.sync_files(
                **self.sync_args([asset_v1]),
                dry_run=False,
                authorized=True,
            )
            changed = self.make_asset(temporary, content=b"%PDF changed")
            plan = publisher.preview_sync(**self.sync_args([changed]))
            self.assertEqual(plan[0]["action"], "conflict")
            self.assertIn("without a Pack version change", plan[0]["reason"])
            self.assertEqual(len(api.uploads), 1)

    def test_manual_drive_edit_is_not_overwritten(self):
        with tempfile.TemporaryDirectory() as temporary:
            publisher, api, _store = self.make_publisher(temporary)
            asset = self.make_asset(temporary)
            publisher.sync_files(
                **self.sync_args([asset]),
                dry_run=False,
                authorized=True,
            )
            file_id = next(iter(api.files))
            api.files[file_id]["md5Checksum"] = "external-edit"
            plan = publisher.preview_sync(**self.sync_args([asset]))
            self.assertEqual(plan[0]["action"], "conflict")
            self.assertIn("changed outside", plan[0]["reason"])

    def test_missing_mapped_file_is_stale_not_recreated(self):
        with tempfile.TemporaryDirectory() as temporary:
            publisher, api, _store = self.make_publisher(temporary)
            asset = self.make_asset(temporary)
            publisher.sync_files(
                **self.sync_args([asset]),
                dry_run=False,
                authorized=True,
            )
            api.files.clear()
            plan = publisher.preview_sync(**self.sync_args([asset]))
            self.assertEqual(plan[0]["action"], "stale")
            self.assertEqual(api.uploads, ["drive-file-1"])

    def test_partial_failure_does_not_block_other_assets(self):
        with tempfile.TemporaryDirectory() as temporary:
            first = self.make_asset(temporary, "SRC-001")
            second = self.make_asset(temporary, "SRC-002", b"%PDF second")
            api = FakeDriveApi()
            api.fail_source_id = "SRC-001"
            publisher, api, _store = self.make_publisher(temporary, api)
            result = publisher.sync_files(
                **self.sync_args([first, second]),
                dry_run=False,
                authorized=True,
            )
            statuses = {item["source_id"]: item["status"] for item in result["results"]}
            self.assertEqual(statuses["SRC-001"], "failed")
            self.assertEqual(statuses["SRC-002"], "created")
            self.assertEqual(len(api.uploads), 1)

    def test_same_content_new_version_updates_metadata_without_reupload(self):
        with tempfile.TemporaryDirectory() as temporary:
            asset = self.make_asset(temporary)
            publisher, api, _store = self.make_publisher(temporary)
            publisher.sync_files(
                **self.sync_args([asset], "1.0.0"),
                dry_run=False,
                authorized=True,
            )
            file_id = next(iter(api.files))
            result = publisher.sync_files(
                **self.sync_args([asset], "1.1.0"),
                dry_run=False,
                authorized=True,
            )
            self.assertEqual(result["results"][0]["status"], "metadata_updated")
            self.assertEqual(api.uploads, [file_id])
            self.assertEqual(api.metadata_updates, [file_id])

    def test_bind_existing_file_requires_user_verification(self):
        with tempfile.TemporaryDirectory() as temporary:
            asset = self.make_asset(temporary)
            publisher, api, _store = self.make_publisher(temporary)
            publisher.sync_files(
                **self.sync_args([asset]),
                dry_run=False,
                authorized=True,
            )
            file_id = next(iter(api.files))
            with self.assertRaises(DriveConsentRequiredError):
                publisher.bind_existing_file(
                    folder_id="selected-folder-id",
                    pack_id="writing",
                    source_id="SRC-001",
                    file_id=file_id,
                    authorized=True,
                )
            bound = publisher.bind_existing_file(
                folder_id="selected-folder-id",
                pack_id="writing",
                source_id="SRC-001",
                file_id=file_id,
                verified_by_user=True,
                authorized=True,
            )
            self.assertEqual(bound["id"], file_id)

    def test_drive_api_multipart_upload(self):
        transport = FakeTransport(
            response(
                payload={
                    "id": "drive-file-1",
                    "name": "source.pdf",
                    "md5Checksum": "abc",
                }
            )
        )
        api = GoogleDriveApi(
            lambda: "private-access-token",
            transport=transport,
        )
        with tempfile.TemporaryDirectory() as temporary:
            path = Path(temporary) / "source.pdf"
            path.write_bytes(b"%PDF small")
            result = api.upload_file(
                path,
                metadata={
                    "name": "source.pdf",
                    "parents": ["folder"],
                    "appProperties": {"openIeltsKey": "key"},
                },
                mime_type="application/pdf",
            )
        self.assertEqual(result["id"], "drive-file-1")
        request = transport.calls[0]
        self.assertEqual(request["method"], "POST")
        self.assertIn("uploadType=multipart", request["url"])
        self.assertIn("multipart/related", request["headers"]["Content-Type"])
        self.assertIn(b"openIeltsKey", request["body"])
        self.assertIn(b"%PDF small", request["body"])
        self.assertEqual(
            request["headers"]["Authorization"],
            "Bearer private-access-token",
        )

    def test_drive_api_resumable_upload_for_large_files(self):
        metadata = {
            "id": "drive-file-large",
            "name": "large.pdf",
            "mimeType": "application/pdf",
            "md5Checksum": "md5",
        }
        transport = FakeTransport(
            response(
                headers={
                    "Location": "https://www.googleapis.com/upload/drive/v3/files?upload_id=session"
                }
            ),
            response(payload=metadata),
        )
        api = GoogleDriveApi(
            lambda: "private-access-token",
            transport=transport,
            chunk_size=6 * 1024 * 1024,
        )
        with tempfile.TemporaryDirectory() as temporary:
            path = Path(temporary) / "large.pdf"
            path.write_bytes(b"x" * (6 * 1024 * 1024))
            result = api.upload_file(
                path,
                metadata={"name": "large.pdf", "parents": ["folder"]},
                mime_type="application/pdf",
            )
        self.assertEqual(result["id"], "drive-file-large")
        self.assertEqual([call["method"] for call in transport.calls], ["POST", "PUT"])
        self.assertIn("uploadType=resumable", transport.calls[0]["url"])
        self.assertEqual(len(transport.calls[1]["body"]), 6 * 1024 * 1024)
        self.assertIn("Content-Range", transport.calls[1]["headers"])

    def test_resumable_upload_queries_offset_after_lost_chunk_response(self):
        metadata = {
            "id": "drive-file-resumed",
            "name": "large.pdf",
            "mimeType": "application/pdf",
            "md5Checksum": "md5",
        }
        transport = FakeTransport(
            response(
                headers={
                    "Location": "https://www.googleapis.com/upload/drive/v3/files?upload_id=session"
                }
            ),
            URLError("response lost after server accepted the chunk"),
            response(308, {}, {"Range": "bytes=0-5242879"}),
            response(payload=metadata),
        )
        api = GoogleDriveApi(
            lambda: "private-access-token",
            transport=transport,
            chunk_size=5 * 1024 * 1024,
        )
        with tempfile.TemporaryDirectory() as temporary:
            path = Path(temporary) / "large.pdf"
            path.write_bytes(b"x" * (6 * 1024 * 1024))
            result = api.upload_file(
                path,
                metadata={"name": "large.pdf", "parents": ["folder"]},
                mime_type="application/pdf",
            )
        self.assertEqual(result["id"], "drive-file-resumed")
        self.assertEqual(
            [call["method"] for call in transport.calls],
            ["POST", "PUT", "PUT", "PUT"],
        )
        self.assertEqual(len(transport.calls[1]["body"]), 5 * 1024 * 1024)
        self.assertEqual(len(transport.calls[2]["body"]), 0)
        self.assertEqual(
            transport.calls[2]["headers"]["Content-Range"], "bytes */6291456"
        )
        self.assertEqual(len(transport.calls[3]["body"]), 1 * 1024 * 1024)
        self.assertIn(
            "bytes 5242880-6291455/6291456",
            transport.calls[3]["headers"]["Content-Range"],
        )

    def test_multipart_write_does_not_replay_ambiguous_server_failure(self):
        transport = FakeTransport(
            response(500, {"error": {"message": "temporary server error"}})
        )
        api = GoogleDriveApi(
            lambda: "private-access-token",
            transport=transport,
            max_retries=3,
        )
        with tempfile.TemporaryDirectory() as temporary:
            path = Path(temporary) / "source.pdf"
            path.write_bytes(b"%PDF small")
            with self.assertRaises(DriveSyncError):
                api.upload_file(
                    path,
                    metadata={"name": "source.pdf", "parents": ["folder"]},
                    mime_type="application/pdf",
                )
        self.assertEqual(len(transport.calls), 1)

    def test_update_upload_keeps_file_id_without_pinning_revisions_forever(self):
        transport = FakeTransport(
            response(
                payload={
                    "id": "drive-file-1",
                    "name": "source.pdf",
                    "md5Checksum": "abc",
                }
            )
        )
        api = GoogleDriveApi(
            lambda: "private-access-token",
            transport=transport,
        )
        with tempfile.TemporaryDirectory() as temporary:
            path = Path(temporary) / "source.pdf"
            path.write_bytes(b"%PDF updated")
            api.upload_file(
                path,
                metadata={"name": "source.pdf", "appProperties": {"openIeltsKey": "key"}},
                mime_type="application/pdf",
                file_id="drive-file-1",
            )
        self.assertIn("/files/drive-file-1?", transport.calls[0]["url"])
        self.assertNotIn("keepRevisionForever=true", transport.calls[0]["url"])
        self.assertEqual(transport.calls[0]["method"], "PATCH")

    def test_drive_api_retries_explicit_quota_rejection(self):
        transport = FakeTransport(
            response(
                403,
                {
                    "error": {
                        "errors": [{"reason": "userRateLimitExceeded"}],
                    }
                },
            ),
            response(payload={"files": []}),
        )
        delays = []
        api = GoogleDriveApi(
            lambda: "private-access-token",
            transport=transport,
            sleep=delays.append,
            jitter=lambda: 0.0,
        )
        files = api.list_files_by_key("folder", "app-key")
        self.assertEqual(files, [])
        self.assertEqual(len(transport.calls), 2)
        self.assertEqual(len(delays), 1)


if __name__ == "__main__":
    unittest.main()
