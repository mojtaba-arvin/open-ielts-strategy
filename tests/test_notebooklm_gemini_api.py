import hashlib
import os
import json
import tempfile
import unittest
from pathlib import Path
from unittest.mock import patch

from scripts.notebooklm.gemini_notebook_api import (
    GeminiNotebookApi,
    NotebookLMApiError,
    NotebookLMConflictError,
    NotebookLMConsentRequiredError,
    NotebookLMEligibilityError,
    NotebookLMStateStore,
    NotebookLMUnsupportedOperationError,
)


def api_response(status=200, payload=None, headers=None):
    return (
        status,
        headers or {},
        json.dumps(payload or {}).encode("utf-8"),
    )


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
        if callable(response):
            return response(method, url, headers, body, timeout)
        return response


class GeminiNotebookApiTests(unittest.TestCase):
    def make_client(self, transport, **overrides):
        values = {
            "token_provider": lambda: "private-access-token",
            "quota_project_id": "test-quota-project",
            "transport": transport,
            "sleep": lambda _delay: None,
            "jitter": lambda: 0.0,
        }
        values.update(overrides)
        return GeminiNotebookApi(**values)

    def test_read_requests_use_oauth_and_optional_quota_project(self):
        transport = FakeTransport(api_response(payload={"notebooks": []}))
        client = self.make_client(transport)

        result = client.list_notebooks(page_size=10)

        self.assertEqual(result["notebooks"], [])
        self.assertEqual(transport.calls[0]["method"], "GET")
        self.assertEqual(
            transport.calls[0]["headers"]["Authorization"],
            "Bearer private-access-token",
        )
        self.assertEqual(
            transport.calls[0]["headers"]["x-goog-user-project"],
            "test-quota-project",
        )
        self.assertIn("/v1/notebooks?pageSize=10", transport.calls[0]["url"])

    def test_notebook_creation_requires_explicit_authorization(self):
        transport = FakeTransport(
            api_response(
                payload={
                    "name": "notebooks/n1",
                    "displayName": "IELTS Edition",
                }
            )
        )
        client = self.make_client(transport)

        with self.assertRaises(NotebookLMConsentRequiredError):
            client.create_notebook("IELTS Edition")
        self.assertEqual(transport.calls, [])

        notebook = client.create_notebook("IELTS Edition", authorized=True)
        self.assertEqual(notebook["name"], "notebooks/n1")
        payload = json.loads(transport.calls[0]["body"])
        self.assertEqual(payload["displayName"], "IELTS Edition")

    def test_create_notebook_once_reuses_private_state_mapping(self):
        notebook = {
            "name": "notebooks/n1",
            "displayName": "IELTS Edition",
        }
        transport = FakeTransport(
            api_response(payload={"notebooks": []}),
            api_response(payload=notebook),
            api_response(payload=notebook),
        )
        with tempfile.TemporaryDirectory() as temporary:
            client = self.make_client(
                transport,
                state_store=NotebookLMStateStore(Path(temporary) / "state.json"),
            )
            first, created_first = client.create_notebook_once(
                "ielts-edition",
                "IELTS Edition",
                authorized=True,
            )
            second, created_second = client.create_notebook_once(
                "ielts-edition",
                "IELTS Edition",
                authorized=True,
            )
        self.assertTrue(created_first)
        self.assertFalse(created_second)
        self.assertEqual(first["name"], second["name"])
        self.assertEqual(
            [call["method"] for call in transport.calls],
            ["GET", "POST", "GET"],
        )

    def test_workspace_account_is_classified_as_ineligible(self):
        transport = FakeTransport(
            api_response(
                403,
                {
                    "error": {
                        "status": "PERMISSION_DENIED",
                        "message": "Workspace account not supported",
                        "details": [
                            {"reason": "WORKSPACE_ACCOUNT_NOT_SUPPORTED"}
                        ],
                    }
                },
            )
        )
        client = self.make_client(transport)

        with self.assertRaises(NotebookLMEligibilityError):
            client.list_notebooks()

    def test_rate_limit_retry_uses_retry_info_but_post_5xx_is_not_replayed(self):
        transport = FakeTransport(
            api_response(
                429,
                {
                    "error": {
                        "status": "RESOURCE_EXHAUSTED",
                        "details": [
                            {
                                "@type": "type.googleapis.com/google.rpc.RetryInfo",
                                "retryDelay": "0.25s",
                            }
                        ],
                    }
                },
            ),
            api_response(payload={"notebooks": []}),
        )
        delays = []
        client = self.make_client(
            transport,
            sleep=delays.append,
            jitter=lambda: 0.0,
            backoff_base=0.1,
        )
        client.list_notebooks()
        self.assertEqual(len(transport.calls), 2)
        self.assertEqual(delays, [0.25])

        post_transport = FakeTransport(
            api_response(500, {"error": {"message": "temporary server error"}})
        )
        post_client = self.make_client(post_transport, max_retries=3)
        with self.assertRaises(NotebookLMApiError):
            post_client.create_notebook("No duplicate", authorized=True)
        self.assertEqual(len(post_transport.calls), 1)

    def test_drive_urls_and_oversized_inline_text_are_rejected(self):
        transport = FakeTransport()
        client = self.make_client(transport)

        with self.assertRaises(NotebookLMUnsupportedOperationError):
            client.create_source(
                "notebooks/n1",
                display_name="Drive document",
                web_url="https://drive.google.com/file/d/example",
                authorized=True,
            )
        with self.assertRaisesRegex(ValueError, "1 MB"):
            client.create_source(
                "notebooks/n1",
                display_name="Large text",
                text_content="x" * 1_000_001,
                authorized=True,
            )
        self.assertEqual(transport.calls, [])

    def test_upload_uses_official_multipart_metadata_and_mime_type(self):
        transport = FakeTransport(
            api_response(
                payload={
                    "source": {
                        "name": "notebooks/n1/sources/s1",
                        "displayName": "source.pdf",
                        "state": "PROCESSING",
                    }
                }
            )
        )
        client = self.make_client(transport)
        with tempfile.TemporaryDirectory() as temporary:
            file_path = Path(temporary) / "source.pdf"
            file_path.write_bytes(b"%PDF-1.7 synthetic test")
            source = client.upload_source(
                "notebooks/n1",
                file_path,
                authorized=True,
            )

        self.assertEqual(source["name"], "notebooks/n1/sources/s1")
        request = transport.calls[0]
        self.assertIn(
            "/upload/v1/notebooks/n1/sources:upload?uploadType=multipart",
            request["url"],
        )
        self.assertIn("multipart/related; boundary=", request["headers"]["Content-Type"])
        self.assertIn(b'"displayName": "source.pdf"', request["body"])
        self.assertIn(b"application/pdf", request["body"])
        self.assertIn(b"%PDF-1.7 synthetic test", request["body"])

    def test_upload_size_limit_is_enforced_before_network_access(self):
        transport = FakeTransport()
        client = self.make_client(transport)
        with tempfile.TemporaryDirectory() as temporary:
            file_path = Path(temporary) / "large.pdf"
            file_path.write_bytes(b"too large")
            with patch(
                "scripts.notebooklm.gemini_notebook_api.MAX_UPLOAD_BYTES",
                4,
            ):
                with self.assertRaisesRegex(ValueError, "200 MiB"):
                    client.upload_source(
                        "notebooks/n1",
                        file_path,
                        authorized=True,
                    )
        self.assertEqual(transport.calls, [])

    def test_add_source_once_is_idempotent_and_state_never_contains_tokens(self):
        source = {
            "name": "notebooks/n1/sources/s1",
            "displayName": "Architecture",
            "state": "ACTIVE",
        }
        transport = FakeTransport(
            api_response(payload={"sources": []}),
            api_response(payload={"source": source}),
            api_response(payload=source),
        )
        with tempfile.TemporaryDirectory() as temporary:
            state_path = Path(temporary) / "private" / "state.json"
            store = NotebookLMStateStore(state_path)
            client = self.make_client(transport, state_store=store)

            first, created_first = client.add_source_once(
                "notebooks/n1",
                display_name="Architecture",
                text_content="# Architecture",
                authorized=True,
            )
            second, created_second = client.add_source_once(
                "notebooks/n1",
                display_name="Architecture",
                text_content="# Architecture",
                authorized=True,
            )

            self.assertTrue(created_first)
            self.assertFalse(created_second)
            self.assertEqual(first["name"], second["name"])
            self.assertEqual(
                [call["method"] for call in transport.calls],
                ["GET", "POST", "GET"],
            )
            state = state_path.read_text(encoding="utf-8")
            self.assertNotIn("private-access-token", state)
            self.assertEqual(state_path.stat().st_mode & 0o777, 0o600)

    def test_same_display_name_with_changed_content_is_not_appended(self):
        source = {
            "name": "notebooks/n1/sources/s1",
            "displayName": "Architecture",
            "state": "ACTIVE",
        }
        transport = FakeTransport(
            api_response(payload={"sources": []}),
            api_response(payload={"source": source}),
        )
        with tempfile.TemporaryDirectory() as temporary:
            client = self.make_client(
                transport,
                state_store=NotebookLMStateStore(Path(temporary) / "state.json"),
            )
            client.add_source_once(
                "notebooks/n1",
                display_name="Architecture",
                text_content="# Version one",
                authorized=True,
            )
            with self.assertRaises(NotebookLMConflictError):
                client.add_source_once(
                    "notebooks/n1",
                    display_name="Architecture",
                    text_content="# Version two",
                    authorized=True,
                )
        self.assertEqual(len(transport.calls), 2)

    def test_unmapped_remote_source_is_reconciled_only_after_user_verification(self):
        source = {
            "name": "notebooks/n1/sources/s9",
            "displayName": "Guide",
            "state": "ACTIVE",
        }
        transport = FakeTransport(
            api_response(payload={"sources": [source]}),
            api_response(payload=source),
        )
        with tempfile.TemporaryDirectory() as temporary:
            store = NotebookLMStateStore(Path(temporary) / "state.json")
            client = self.make_client(transport, state_store=store)
            with self.assertRaises(NotebookLMConflictError):
                client.add_source_once(
                    "notebooks/n1",
                    display_name="Guide",
                    text_content="# Guide",
                    authorized=True,
                )
            digest = hashlib.sha256(
                "text/markdown:# Guide".encode("utf-8")
            ).hexdigest()
            with self.assertRaises(NotebookLMConsentRequiredError):
                client.bind_existing_source(
                    "notebooks/n1",
                    "notebooks/n1/sources/s9",
                    digest=digest,
                    display_name="Guide",
                    mime_type="text/markdown",
                    authorized=True,
                )
            bound = client.bind_existing_source(
                "notebooks/n1",
                "notebooks/n1/sources/s9",
                digest=digest,
                display_name="Guide",
                mime_type="text/markdown",
                verified_by_user=True,
                authorized=True,
            )
            self.assertEqual(bound["name"], source["name"])

    def test_source_polling_returns_terminal_active_state(self):
        transport = FakeTransport(
            api_response(payload={"name": "notebooks/n1/sources/s1", "state": "PROCESSING"}),
            api_response(payload={"name": "notebooks/n1/sources/s1", "state": "ACTIVE"}),
        )
        delays = []
        client = self.make_client(transport, sleep=delays.append)
        source = client.wait_for_source(
            "notebooks/n1/sources/s1",
            timeout_seconds=10,
            initial_delay_seconds=1,
            maximum_delay_seconds=2,
        )
        self.assertEqual(source["state"], "ACTIVE")
        self.assertEqual(delays, [1])

    def test_capability_matrix_discloses_unsupported_operations(self):
        capabilities = GeminiNotebookApi.capabilities()
        self.assertIn("upload_file_source", capabilities["supported"])
        self.assertIn("delete_source", capabilities["unsupported"])
        self.assertIn("query_notebook", capabilities["unsupported"])
        self.assertFalse(capabilities["account_eligibility"]["google_workspace_accounts"])
        self.assertFalse(capabilities["auth"]["api_keys_supported"])


    def test_create_source_uses_official_camel_case_json_fields(self):
        transport = FakeTransport(api_response(payload={"name": "notebooks/n1/sources/s1"}))
        client = self.make_client(transport)
        client.create_source(
            "notebooks/n1",
            display_name="Public guide",
            web_url="https://example.org/guide",
            authorized=True,
        )
        payload = json.loads(transport.calls[0]["body"])
        self.assertEqual(payload["displayName"], "Public guide")
        self.assertEqual(payload["webContent"]["url"], "https://example.org/guide")
        self.assertNotIn("display_name", payload)
        self.assertNotIn("web_content", payload)

    def test_text_source_uses_official_camel_case_json_fields(self):
        transport = FakeTransport(api_response(payload={"name": "notebooks/n1/sources/s2"}))
        client = self.make_client(transport)
        client.create_source(
            "notebooks/n1",
            display_name="Markdown guide",
            text_content="# IELTS",
            mime_type="text/markdown",
            authorized=True,
        )
        payload = json.loads(transport.calls[0]["body"])
        self.assertEqual(payload["displayName"], "Markdown guide")
        self.assertEqual(payload["textContent"]["content"], "# IELTS")
        self.assertEqual(payload["mimeType"], "text/markdown")

    def test_update_notebook_uses_official_camel_case_json_field(self):
        transport = FakeTransport(api_response(payload={"name": "notebooks/n1", "displayName": "Renamed"}))
        client = self.make_client(transport)
        client.update_notebook_display_name("notebooks/n1", "Renamed", authorized=True)
        payload = json.loads(transport.calls[0]["body"])
        self.assertEqual(payload["displayName"], "Renamed")
        self.assertNotIn("display_name", payload)
        self.assertIn("updateMask=displayName", transport.calls[0]["url"])

    def test_nested_resource_names_are_rejected_for_notebook_operations(self):
        transport = FakeTransport()
        client = self.make_client(transport)
        with self.assertRaisesRegex(ValueError, r"notebooks/\{notebook\}"):
            client.get_notebook("notebooks/n1/sources/s1")
        with self.assertRaisesRegex(ValueError, r"notebooks/\{notebook\}"):
            client.update_notebook_display_name(
                "notebooks/n1/sources/s1", "invalid", authorized=True
            )
        self.assertEqual(transport.calls, [])

    def test_public_web_source_urls_reject_credentials_and_private_hosts(self):
        transport = FakeTransport()
        client = self.make_client(transport)
        for url in (
            "https://user:password@example.org/guide",
            "https://localhost/guide",
            "https://127.0.0.1/guide",
            "https://[::1]/guide",
        ):
            with self.subTest(url=url):
                with self.assertRaises(ValueError):
                    client.create_source(
                        "notebooks/n1",
                        display_name="Unsafe URL",
                        web_url=url,
                        authorized=True,
                    )
        self.assertEqual(transport.calls, [])

    def test_state_store_secures_existing_file_and_rejects_symlinks(self):
        if os.name == "nt":
            self.skipTest("POSIX mode bits and symlink creation are not portable on Windows")
        with tempfile.TemporaryDirectory() as temporary:
            state_path = Path(temporary) / "state.json"
            state_path.write_text(
                json.dumps({"schema_version": 1, "notebooks": {}, "sources": {}}),
                encoding="utf-8",
            )
            state_path.chmod(0o644)
            store = NotebookLMStateStore(state_path)
            self.assertIsNone(store.get_notebook("missing"))
            self.assertEqual(state_path.stat().st_mode & 0o777, 0o600)

            target = Path(temporary) / "target.json"
            target.write_text(
                json.dumps({"schema_version": 1, "notebooks": {}, "sources": {}}),
                encoding="utf-8",
            )
            link = Path(temporary) / "link.json"
            link.symlink_to(target)
            with self.assertRaises(NotebookLMApiError):
                NotebookLMStateStore(link).get_notebook("missing")


if __name__ == "__main__":
    unittest.main()
