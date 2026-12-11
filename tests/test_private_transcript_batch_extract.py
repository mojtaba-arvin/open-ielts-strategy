import contextlib
import io
import json
import os
import tempfile
import unittest
from pathlib import Path

from scripts.private_transcript_batch_extract import _git_blob_sha, main


class ExactSpanProvider:
    def __init__(self):
        self.calls = 0

    def extract(self, source_text):
        self.calls += 1
        return {
            "summary": "Synthetic summary.",
            "items": [{
                "kind": "recommendation",
                "text": source_text,
                "start_char": 0,
                "end_char": len(source_text),
                "topic_tags": ["synthetic"],
                "rationale": "Exact source span; review required.",
            }],
        }


class PrivateTranscriptBatchExtractTests(unittest.TestCase):
    def make_corpus(self, directory, source_id="TR-123", identity_review="clear"):
        root = Path(directory)
        source_dir = root / "private-source"
        source_file = source_dir / "nested" / "sample.srt"
        source_file.parent.mkdir(parents=True)
        transcript = (
            "1\n00:00:00,000 --> 00:00:01,000\n"
            "PRIVATE_BATCH_SENTINEL synthetic transcript text\n"
        )
        raw = transcript.encode("utf-8")
        source_file.write_bytes(raw)
        manifest = {
            "manifest_version": 1,
            "records": [{
                "source_id": source_id,
                "video_id": "AbCdEfGhIjK",
                "file_paths": ["nested/sample.srt"],
                "git_blob_shas": [_git_blob_sha(raw)],
                "processing_status": "pending",
                "identity_review": identity_review,
                "review_flags": ["episode_number_collision"] if identity_review == "needs_review" else [],
            }],
        }
        manifest_path = root / "private-manifest.json"
        manifest_path.write_text(json.dumps(manifest), encoding="utf-8")
        output_dir = root / "private-output"
        return source_dir, manifest_path, output_dir, source_file, transcript

    def run_batch(self, source_dir, manifest_path, output_dir, provider_factory, extra_args=None):
        stdout = io.StringIO()
        stderr = io.StringIO()
        args = [
            "--source-dir", str(source_dir),
            "--manifest", str(manifest_path),
            "--output-dir", str(output_dir),
            "--model", "local-test-model",
        ] + (extra_args or [])
        with contextlib.redirect_stdout(stdout), contextlib.redirect_stderr(stderr):
            code = main(args, provider_factory=provider_factory)
        return code, stdout.getvalue(), stderr.getvalue()

    def test_batch_processes_privately_and_resumes_without_reextracting(self):
        with tempfile.TemporaryDirectory() as directory:
            source_dir, manifest, output_dir, _, sentinel_text = self.make_corpus(directory)
            provider = ExactSpanProvider()
            factory_calls = []

            def factory(*args, **kwargs):
                factory_calls.append((args, kwargs))
                return provider

            code, stdout, stderr = self.run_batch(source_dir, manifest, output_dir, factory)
            self.assertEqual(code, 0)
            self.assertEqual(stderr, "")
            self.assertNotIn("PRIVATE_BATCH_SENTINEL", stdout)
            summary = json.loads(stdout)
            self.assertEqual(summary["processed"], 1)
            self.assertEqual(summary["failed"], 0)
            self.assertEqual(provider.calls, 1)
            self.assertEqual(len(factory_calls), 1)

            artifacts = list(output_dir.glob("TR-123--*.json"))
            self.assertEqual(len(artifacts), 1)
            artifact = json.loads(artifacts[0].read_text(encoding="utf-8"))
            self.assertIn("PRIVATE_BATCH_SENTINEL", artifact["candidates"][0]["text"])
            self.assertEqual(artifact["source_id"], "TR-123")
            self.assertFalse(artifact["claim_eligible"])
            self.assertEqual(artifact["publication_status"], "not_approved")
            self.assertEqual(artifacts[0].stat().st_mode & 0o777, 0o600)
            self.assertEqual(output_dir.stat().st_mode & 0o777, 0o700)

            progress = (output_dir / "progress.json").read_text(encoding="utf-8")
            self.assertNotIn("PRIVATE_BATCH_SENTINEL", progress)
            self.assertEqual((output_dir / "progress.json").stat().st_mode & 0o777, 0o600)

            code, stdout, stderr = self.run_batch(source_dir, manifest, output_dir, factory)
            self.assertEqual(code, 0)
            self.assertEqual(stderr, "")
            self.assertEqual(json.loads(stdout)["skipped"], 1)
            self.assertEqual(provider.calls, 1)

    def test_ambiguous_episode_keeps_video_id_and_review_flag(self):
        with tempfile.TemporaryDirectory() as directory:
            source_dir, manifest, output_dir, _, _ = self.make_corpus(
                directory, source_id="YT-AbCdEfGhIjK", identity_review="needs_review"
            )
            provider = ExactSpanProvider()
            code, stdout, _ = self.run_batch(
                source_dir, manifest, output_dir, lambda *args, **kwargs: provider
            )
            self.assertEqual(code, 0)
            self.assertEqual(json.loads(stdout)["identity_review_sources"], 1)
            artifacts = list(output_dir.glob("YT-AbCdEfGhIjK--*.json"))
            self.assertEqual(len(artifacts), 1)
            artifact = json.loads(artifacts[0].read_text(encoding="utf-8"))
            self.assertEqual(artifact["source_id"], "YT-AbCdEfGhIjK")
            self.assertEqual(artifact["identity_review"], "needs_review")
            self.assertEqual(artifact["identity_review_flags"], ["episode_number_collision"])

    def test_blob_mismatch_fails_closed_without_echoing_source(self):
        with tempfile.TemporaryDirectory() as directory:
            source_dir, manifest, output_dir, source_file, _ = self.make_corpus(directory)
            source_file.write_text("PRIVATE_BATCH_SENTINEL changed source", encoding="utf-8")
            provider = ExactSpanProvider()
            code, stdout, stderr = self.run_batch(
                source_dir, manifest, output_dir, lambda *args, **kwargs: provider
            )
            self.assertEqual(code, 1)
            self.assertNotIn("PRIVATE_BATCH_SENTINEL", stdout + stderr)
            self.assertEqual(json.loads(stdout)["failed"], 1)
            self.assertEqual(provider.calls, 0)
            self.assertEqual(list(output_dir.glob("*.json")), [output_dir / "progress.json"])

    def test_dry_run_checks_source_integrity_without_model_initialization(self):
        with tempfile.TemporaryDirectory() as directory:
            source_dir, manifest, output_dir, _, _ = self.make_corpus(directory)
            factory_calls = []
            code, stdout, stderr = self.run_batch(
                source_dir, manifest, output_dir,
                lambda *args, **kwargs: factory_calls.append(args),
                ["--dry-run"],
            )
            self.assertEqual(code, 0)
            self.assertEqual(stderr, "")
            self.assertEqual(json.loads(stdout)["valid_sources"], 1)
            self.assertEqual(factory_calls, [])
            self.assertFalse(output_dir.exists())

    def test_remote_model_endpoint_is_rejected_before_provider_initialization(self):
        with tempfile.TemporaryDirectory() as directory:
            source_dir, manifest, output_dir, _, _ = self.make_corpus(directory)
            factory_calls = []
            code, stdout, stderr = self.run_batch(
                source_dir, manifest, output_dir,
                lambda *args, **kwargs: factory_calls.append(args),
                ["--endpoint", "https://example.invalid/api/generate"],
            )
            self.assertEqual(code, 2)
            self.assertEqual(stdout, "")
            self.assertNotIn("example.invalid", stderr)
            self.assertEqual(factory_calls, [])
            self.assertFalse(output_dir.exists())

    def test_output_inside_public_repository_is_rejected(self):
        with tempfile.TemporaryDirectory() as directory:
            source_dir, manifest, _, _, _ = self.make_corpus(directory)
            from scripts.private_transcript_batch_extract import ROOT
            unsafe_output = ROOT / ".private-batch-test-output"
            code, stdout, stderr = self.run_batch(
                source_dir, manifest, unsafe_output,
                lambda *args, **kwargs: ExactSpanProvider(),
            )
            self.assertEqual(code, 2)
            self.assertEqual(stdout, "")
            self.assertNotIn(str(unsafe_output), stderr)
            self.assertFalse(unsafe_output.exists())


if __name__ == "__main__":
    unittest.main()
