import io
import json
import unittest
from unittest.mock import patch

from open_ielts_strategy.semantic_extraction import (
    ExtractionError, OllamaLocalProvider, normalize_quoted_extraction, validate_extraction,
)


class SemanticExtractionTests(unittest.TestCase):
    def setUp(self):
        self.source = "For IELTS Writing Task 2, plan before drafting."

    def item(self, kind="recommendation"):
        return {
            "kind": kind, "text": self.source, "start_char": 0,
            "end_char": len(self.source), "topic_tags": ["writing_task_2"],
            "rationale": "The source directly recommends planning.",
        }

    def test_exact_source_span_is_required(self):
        result = validate_extraction({"summary": "A planning tip.", "items": [self.item()]}, self.source)
        self.assertEqual(result["items"][0]["status"], "needs_review")
        self.assertFalse(result["claim_eligible"])

    def test_wrong_offset_and_wrong_quote_are_rejected(self):
        item = self.item()
        item["start_char"] = 1
        with self.assertRaises(ExtractionError):
            validate_extraction({"summary": "", "items": [item]}, self.source)

    def test_unknown_kind_and_extra_fields_are_rejected(self):
        item = self.item("official_band")
        with self.assertRaises(ExtractionError):
            validate_extraction({"summary": "", "items": [item]}, self.source)
        item = self.item()
        item["verified"] = True
        with self.assertRaises(ExtractionError):
            validate_extraction({"summary": "", "items": [item]}, self.source)

    def test_non_string_kind_is_rejected_cleanly(self):
        item = self.item()
        item["kind"] = []
        with self.assertRaises(ExtractionError):
            validate_extraction({"summary": "", "items": [item]}, self.source)

    def test_quote_normalization_derives_unicode_offsets_and_handles_repeated_quotes(self):
        source = "Use a plan. 🙂 Use a plan."
        payload = {
            "summary": "Planning advice.",
            "items": [
                {"kind": "recommendation", "quote": "Use a plan.", "topic_tags": ["writing"], "rationale": "First occurrence."},
                {"kind": "recommendation", "quote": "Use a plan.", "topic_tags": ["writing"], "rationale": "Second occurrence."},
            ],
        }
        result = normalize_quoted_extraction(payload, source)
        first, second = result["items"]
        self.assertEqual(source[first["start_char"]:first["end_char"]], "Use a plan.")
        self.assertEqual(source[second["start_char"]:second["end_char"]], "Use a plan.")
        self.assertGreater(second["start_char"], first["start_char"])
        self.assertEqual(set(result), {"summary", "items"})
        self.assertEqual(set(result["items"][0]), {"kind", "text", "start_char", "end_char", "topic_tags", "rationale"})

    def test_quote_normalization_tolerates_whitespace_changes_but_preserves_source_slice(self):
        source = "First line\n\tcontinues here.  Second sentence."
        payload = {
            "summary": "",
            "items": [{
                "kind": "recommendation",
                "quote": "First line continues here.",
                "topic_tags": ["writing"],
                "rationale": "Whitespace-only normalization.",
            }],
        }
        result = normalize_quoted_extraction(payload, source)
        item = result["items"][0]
        self.assertEqual(item["text"], "First line\n\tcontinues here.")
        self.assertEqual(source[item["start_char"]:item["end_char"]], item["text"])

    def test_quote_normalization_rejects_paraphrases_not_found_in_source(self):
        payload = {
            "summary": "",
            "items": [{
                "kind": "recommendation", "quote": "Plan before writing.",
                "topic_tags": ["writing"], "rationale": "Paraphrase.",
            }],
        }
        with self.assertRaises(ExtractionError):
            normalize_quoted_extraction(payload, self.source)

    def test_quote_normalization_rejects_out_of_order_quotes(self):
        source = "First sentence. Second sentence."
        payload = {
            "summary": "",
            "items": [
                {"kind": "recommendation", "quote": "Second sentence.", "topic_tags": [], "rationale": ""},
                {"kind": "recommendation", "quote": "First sentence.", "topic_tags": [], "rationale": ""},
            ],
        }
        with self.assertRaises(ExtractionError):
            normalize_quoted_extraction(payload, source)

    def test_provider_refuses_remote_endpoints(self):
        with self.assertRaises(ValueError):
            OllamaLocalProvider("qwen", "https://example.com/api")
        with self.assertRaises(ValueError):
            OllamaLocalProvider("qwen", "http://192.168.1.10:11434/api/generate")

    def test_ollama_timeout_allows_cpu_only_runner_inference(self):
        self.assertEqual(OllamaLocalProvider("qwen").timeout_seconds, 300)

    def test_local_http_redirects_are_not_followed(self):
        from open_ielts_strategy.semantic_extraction import _NoRedirect
        handler = _NoRedirect()
        self.assertIsNone(handler.redirect_request(None, None, 302, "Found", {}, "https://remote.example"))

    def test_ollama_selects_source_chunk_ids_and_python_supplies_exact_spans(self):
        response_payload = {
            "summary": "A planning tip.",
            "items": [{
                "source_chunk_id": 0,
                "kind": "recommendation",
                "topic_tags": ["Writing Task 2", "Task-Response"],
                "rationale": "The selected source chunk contains a planning recommendation.",
            }],
        }
        outer = json.dumps({"response": json.dumps(response_payload)}).encode("utf-8")

        class FakeOpener:
            def open(self, request, timeout):
                body = json.loads(request.data.decode("utf-8"))
                self_test.assertFalse(body["think"])
                self_test.assertEqual(body["options"]["temperature"], 0)
                schema = body["format"]
                self_test.assertIs(schema["additionalProperties"], False)
                item_schema = schema["properties"]["items"]["items"]
                self_test.assertEqual(set(item_schema["required"]), {"source_chunk_id", "kind", "topic_tags", "rationale"})
                self_test.assertEqual(schema["properties"]["items"]["maxItems"], 20)
                self_test.assertIn("Do not copy, rewrite, summarize, or invent source text", body["prompt"])
                self_test.assertIn('"text": "For IELTS Writing Task 2, plan before drafting."', body["prompt"])
                self_test.assertEqual(timeout, 300)
                return io.BytesIO(outer)

        self_test = self
        with patch("urllib.request.build_opener", return_value=FakeOpener()):
            result = OllamaLocalProvider("qwen3:8b").extract(self.source)
        item = result["items"][0]
        self.assertEqual(item["text"], self.source)
        self.assertEqual((item["start_char"], item["end_char"]), (0, len(self.source)))
        self.assertEqual(item["topic_tags"], ["writing_task_2", "task_response"])
        self.assertEqual(set(result), {"summary", "items"})
        self.assertEqual(set(item), {"kind", "text", "start_char", "end_char", "topic_tags", "rationale"})

    def test_ollama_rejects_unknown_source_chunk_ids(self):
        response_payload = {
            "summary": "",
            "items": [{
                "source_chunk_id": 99, "kind": "recommendation",
                "topic_tags": [], "rationale": "Unknown selection.",
            }],
        }
        outer = json.dumps({"response": json.dumps(response_payload)}).encode("utf-8")
        fake = type("FakeOpener", (), {
            "open": lambda self, request, timeout: io.BytesIO(outer)
        })()
        with patch("urllib.request.build_opener", return_value=fake):
            with self.assertRaises(ExtractionError) as raised:
                OllamaLocalProvider("qwen3:8b").extract(self.source)
        self.assertEqual(raised.exception.diagnostic_code, "chunk_id_invalid")

    def test_ollama_deduplicates_repeated_source_chunk_ids_deterministically(self):
        response_payload = {
            "summary": "A planning tip.",
            "items": [
                {
                    "source_chunk_id": 0, "kind": "recommendation",
                    "topic_tags": ["writing"], "rationale": "First selection.",
                },
                {
                    "source_chunk_id": 0, "kind": "recommendation",
                    "topic_tags": ["writing"], "rationale": "Repeated selection.",
                },
            ],
        }
        outer = json.dumps({"response": json.dumps(response_payload)}).encode("utf-8")
        fake = type("FakeOpener", (), {
            "open": lambda self, request, timeout: io.BytesIO(outer)
        })()
        with patch("urllib.request.build_opener", return_value=fake):
            result = OllamaLocalProvider("qwen3:8b").extract(self.source)
        self.assertEqual(len(result["items"]), 1)
        item = result["items"][0]
        self.assertEqual(item["text"], self.source)
        self.assertEqual(item["rationale"], "First selection.")
        self.assertEqual((item["start_char"], item["end_char"]), (0, len(self.source)))

    def test_empty_or_oversized_output_is_rejected(self):
        with self.assertRaises(ExtractionError):
            validate_extraction({"summary": "", "items": []}, "")
        with self.assertRaises(ExtractionError):
            validate_extraction({"summary": "", "items": "not-list"}, self.source)
