import hashlib
import json
import tempfile
import unittest
import zipfile
from pathlib import Path

from scripts.notebooklm.publisher import PublicationError, build_pack


def write_json(path: Path, value: dict) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(json.dumps(value), encoding="utf-8")


def fixture(root: Path, *, approved: bool = True) -> str:
    pack_dir = root / "notebooklm" / "packs" / "writing"
    source_path = pack_dir / "sources" / "wrt-001.md"
    source_path.parent.mkdir(parents=True)
    content = "# Prompt analysis\n\nIdentify the task, constraints, and required response.\n"
    source_path.write_text(content, encoding="utf-8")
    digest = hashlib.sha256(content.encode("utf-8")).hexdigest()
    status = "covered_by_project_license" if approved else "pending"
    write_json(root / "notebooklm" / "edition.json", {
        "schema_version": 1,
        "edition_id": "notebooklm",
        "version": "0.1.0",
        "release_notes": "Initial test Edition release notes.",
        "packs": ["writing"],
    })
    write_json(pack_dir / "pack.json", {
        "schema_version": 1,
        "edition_id": "notebooklm",
        "pack_id": "writing",
        "version": "0.1.0",
        "title": "Writing",
        "description": "Original writing strategy source.",
        "language": "en",
        "release_notes": "Initial test Pack release notes.",
        "source_budget": {"max_sources": 40, "max_total_words": 1000},
        "sources": ["metadata/wrt-001.json"],
    })
    write_json(pack_dir / "metadata" / "wrt-001.json", {
        "schema_version": 1,
        "source_id": "wrt-001",
        "title": "Prompt analysis",
        "path": "sources/wrt-001.md",
        "language": "en",
        "content_origin": "original",
        "rights": {
            "publication_status": status,
            "permitted_operations": ["redistribute_source"],
            "rights_holder": "Project author",
            "license_expression": "MIT",
            "evidence_ref": "project-license:MIT",
            "reviewer": "maintainer",
            "reviewed_at": "2026-12-21T12:00:00Z",
            "content_digest": digest,
            "scope": {
                "content_digest": digest,
                "edition_id": "notebooklm",
                "pack_ids": ["writing"],
                "formats": ["markdown", "zip"],
                "territories": ["worldwide"],
                "audiences": ["public"],
                "permitted_operations": ["redistribute_source"],
                "valid_from": "2026-01-01T00:00:00Z",
                "expires_at": "2099-01-01T00:00:00Z",
            },
        },
        "content_review": {
            "status": "approved",
            "reviewer": "editor",
            "reviewed_at": "2026-12-21T12:00:00Z",
            "content_digest": digest,
        },
        "privacy_review": {
            "status": "approved",
            "reviewer": "privacy-reviewer",
            "reviewed_at": "2026-12-21T12:00:00Z",
            "content_digest": digest,
        },
        "publication_approval": {
            "status": status,
            "reviewer": "maintainer",
            "reviewed_at": "2026-12-21T12:00:00Z",
            "content_digest": digest,
        },
    })
    return digest


class NotebookLMPublisherTests(unittest.TestCase):
    def test_build_is_deterministic_and_writes_checksums(self):
        with tempfile.TemporaryDirectory() as temporary:
            root = Path(temporary) / "repo"
            output = Path(temporary) / "out"
            fixture(root)
            commit = "a" * 40
            first = build_pack(root, "writing", output, commit)
            first_zip = Path(first["archive"]).read_bytes()
            with self.assertRaises(PublicationError):
                build_pack(root, "writing", output, commit)
            second_output = Path(temporary) / "out-second"
            second = build_pack(root, "writing", second_output, commit)
            self.assertEqual(first["manifest_sha256"], second["manifest_sha256"])
            self.assertEqual(first_zip, Path(second["archive"]).read_bytes())
            checksums = (Path(first["directory"]) / "checksums.sha256").read_text(encoding="utf-8")
            self.assertIn("manifest.json", checksums)
            self.assertIn("sources/wrt-001.md", checksums)
            with zipfile.ZipFile(first["archive"]) as archive:
                self.assertEqual(archive.namelist(), [
                    "checksums.sha256", "manifest.json", "sources/wrt-001.md"
                ])

    def test_pending_rights_fail_closed(self):
        with tempfile.TemporaryDirectory() as temporary:
            root = Path(temporary) / "repo"
            fixture(root, approved=False)
            metadata = root / "notebooklm/packs/writing/metadata/wrt-001.json"
            record = json.loads(metadata.read_text(encoding="utf-8"))
            record["content_origin"] = "third_party"
            write_json(metadata, record)
            with self.assertRaisesRegex(PublicationError, "publication_status must be approved"):
                build_pack(root, "writing", Path(temporary) / "out", "a" * 40)

    def test_digest_mismatch_blocks_publication(self):
        with tempfile.TemporaryDirectory() as temporary:
            root = Path(temporary) / "repo"
            fixture(root)
            metadata = root / "notebooklm/packs/writing/metadata/wrt-001.json"
            record = json.loads(metadata.read_text(encoding="utf-8"))
            record["rights"]["content_digest"] = "0" * 64
            write_json(metadata, record)
            with self.assertRaisesRegex(PublicationError, "content_digest does not match"):
                build_pack(root, "writing", Path(temporary) / "out", "a" * 40)

    def test_original_project_content_does_not_need_separate_publication_approval(self):
        with tempfile.TemporaryDirectory() as temporary:
            root = Path(temporary) / "repo"
            fixture(root)
            metadata = root / "notebooklm/packs/writing/metadata/wrt-001.json"
            record = json.loads(metadata.read_text(encoding="utf-8"))
            record.pop("publication_approval")
            record.pop("content_review")
            record.pop("privacy_review")
            write_json(metadata, record)
            result = build_pack(root, "writing", Path(temporary) / "out", "a" * 40)
            manifest = json.loads((Path(result["directory"]) / "manifest.json").read_text(encoding="utf-8"))
            source = manifest["sources"][0]
            self.assertEqual(source["educational_review_status"], "not_required_first_party")
            self.assertEqual(source["privacy_review_status"], "automated_checks_only")
            self.assertEqual(source["publication_approval_status"], "covered_by_project_license")

    def test_project_license_cannot_authorize_third_party_content(self):
        with tempfile.TemporaryDirectory() as temporary:
            root = Path(temporary) / "repo"
            fixture(root)
            metadata = root / "notebooklm/packs/writing/metadata/wrt-001.json"
            record = json.loads(metadata.read_text(encoding="utf-8"))
            record["content_origin"] = "third_party"
            record["rights"]["publication_status"] = "approved"
            record["rights"]["evidence_ref"] = "project-license:MIT"
            write_json(metadata, record)
            with self.assertRaisesRegex(PublicationError, "project license cannot authorize third-party"):
                build_pack(root, "writing", Path(temporary) / "out", "a" * 40)

    def test_path_traversal_is_rejected(self):
        with tempfile.TemporaryDirectory() as temporary:
            root = Path(temporary) / "repo"
            fixture(root)
            metadata = root / "notebooklm/packs/writing/metadata/wrt-001.json"
            record = json.loads(metadata.read_text(encoding="utf-8"))
            record["path"] = "../outside.md"
            write_json(metadata, record)
            with self.assertRaisesRegex(PublicationError, "unsafe path"):
                build_pack(root, "writing", Path(temporary) / "out", "a" * 40)

    def test_private_key_material_is_rejected(self):
        with tempfile.TemporaryDirectory() as temporary:
            root = Path(temporary) / "repo"
            fixture(root)
            source = root / "notebooklm/packs/writing/sources/wrt-001.md"
            source.write_text("-----BEGIN PRIVATE KEY-----\nsecret\n", encoding="utf-8")
            digest = hashlib.sha256(source.read_bytes()).hexdigest()
            metadata = root / "notebooklm/packs/writing/metadata/wrt-001.json"
            record = json.loads(metadata.read_text(encoding="utf-8"))
            record["rights"]["content_digest"] = digest
            record["rights"]["scope"]["content_digest"] = digest
            record["content_review"]["content_digest"] = digest
            record["privacy_review"]["content_digest"] = digest
            record["publication_approval"]["content_digest"] = digest
            write_json(metadata, record)
            with self.assertRaisesRegex(PublicationError, "credential/private-key"):
                build_pack(root, "writing", Path(temporary) / "out", "a" * 40)

    def test_invalid_source_commit_is_rejected(self):
        with tempfile.TemporaryDirectory() as temporary:
            root = Path(temporary) / "repo"
            fixture(root)
            with self.assertRaisesRegex(PublicationError, "full lowercase Git SHA"):
                build_pack(root, "writing", Path(temporary) / "out", "not-a-sha")


    def test_rights_scope_must_cover_target_pack(self):
        with tempfile.TemporaryDirectory() as temporary:
            root = Path(temporary) / "repo"
            fixture(root)
            metadata = root / "notebooklm/packs/writing/metadata/wrt-001.json"
            record = json.loads(metadata.read_text(encoding="utf-8"))
            record["rights"]["scope"]["pack_ids"] = ["speaking"]
            write_json(metadata, record)
            with self.assertRaisesRegex(PublicationError, "does not include this Pack"):
                build_pack(root, "writing", Path(temporary) / "out", "a" * 40)

    def test_expired_rights_scope_blocks_publication(self):
        with tempfile.TemporaryDirectory() as temporary:
            root = Path(temporary) / "repo"
            fixture(root)
            metadata = root / "notebooklm/packs/writing/metadata/wrt-001.json"
            record = json.loads(metadata.read_text(encoding="utf-8"))
            record["rights"]["scope"]["expires_at"] = "2020-01-01T00:00:00Z"
            write_json(metadata, record)
            with self.assertRaisesRegex(PublicationError, "rights scope has expired"):
                build_pack(root, "writing", Path(temporary) / "out", "a" * 40)

    def test_scope_must_allow_public_worldwide_markdown_and_zip(self):
        with tempfile.TemporaryDirectory() as temporary:
            root = Path(temporary) / "repo"
            fixture(root)
            metadata = root / "notebooklm/packs/writing/metadata/wrt-001.json"
            record = json.loads(metadata.read_text(encoding="utf-8"))
            record["rights"]["scope"]["audiences"] = ["internal"]
            write_json(metadata, record)
            with self.assertRaisesRegex(PublicationError, "public distribution"):
                build_pack(root, "writing", Path(temporary) / "out", "a" * 40)

    def test_project_derived_content_uses_mit_without_manual_approvals(self):
        with tempfile.TemporaryDirectory() as temporary:
            root = Path(temporary) / "repo"
            fixture(root)
            skill = root / "skills" / "ielts-writing-feedback" / "SKILL.md"
            skill.parent.mkdir(parents=True)
            skill.write_text("# Project-owned Skill\n", encoding="utf-8")
            metadata = root / "notebooklm/packs/writing/metadata/wrt-001.json"
            record = json.loads(metadata.read_text(encoding="utf-8"))
            record["content_origin"] = "derived"
            record["derived_from"] = ["project:skills/ielts-writing-feedback/SKILL.md"]
            record["rights"]["publication_status"] = "covered_by_project_license"
            operations = ["transform_or_adapt", "redistribute_derived_content"]
            record["rights"]["permitted_operations"] = operations
            record["rights"]["scope"]["permitted_operations"] = operations
            record.pop("content_review")
            record.pop("privacy_review")
            record.pop("publication_approval")
            write_json(metadata, record)
            result = build_pack(root, "writing", Path(temporary) / "out", "a" * 40)
            manifest = json.loads((Path(result["directory"]) / "manifest.json").read_text(encoding="utf-8"))
            source = manifest["sources"][0]
            self.assertEqual(source["content_origin"], "derived")
            self.assertEqual(source["rights_status"], "covered_by_project_license")
            self.assertEqual(source["educational_review_status"], "not_required_first_party")
            self.assertEqual(source["privacy_review_status"], "automated_checks_only")
            self.assertEqual(source["publication_approval_status"], "covered_by_project_license")

    def test_derived_content_requires_explicit_adaptation_rights(self):
        with tempfile.TemporaryDirectory() as temporary:
            root = Path(temporary) / "repo"
            fixture(root)
            metadata = root / "notebooklm/packs/writing/metadata/wrt-001.json"
            record = json.loads(metadata.read_text(encoding="utf-8"))
            record["content_origin"] = "derived"
            record["rights"]["publication_status"] = "approved"
            record["publication_approval"]["status"] = "approved"
            record["rights"]["evidence_ref"] = "rights-record:WRT-001"
            record["derived_from"] = ["external-source:abc"]
            operations = ["transform_or_adapt", "redistribute_derived_content"]
            record["rights"]["permitted_operations"] = operations
            record["rights"]["scope"]["permitted_operations"] = operations
            write_json(metadata, record)
            result = build_pack(root, "writing", Path(temporary) / "out", "a" * 40)
            manifest = json.loads((Path(result["directory"]) / "manifest.json").read_text(encoding="utf-8"))
            self.assertEqual(manifest["sources"][0]["content_origin"], "derived")
            self.assertEqual(manifest["sources"][0]["derived_from"], ["external-source:abc"])


    def test_per_source_byte_budget_blocks_publication(self):
        with tempfile.TemporaryDirectory() as temporary:
            root = Path(temporary) / "repo"
            fixture(root)
            pack_file = root / "notebooklm/packs/writing/pack.json"
            pack = json.loads(pack_file.read_text(encoding="utf-8"))
            pack["source_budget"]["max_source_bytes"] = 10
            write_json(pack_file, pack)
            with self.assertRaisesRegex(PublicationError, "source exceeds its configured byte budget"):
                build_pack(root, "writing", Path(temporary) / "out", "a" * 40)

    def test_total_byte_budget_blocks_publication(self):
        with tempfile.TemporaryDirectory() as temporary:
            root = Path(temporary) / "repo"
            fixture(root)
            pack_file = root / "notebooklm/packs/writing/pack.json"
            pack = json.loads(pack_file.read_text(encoding="utf-8"))
            pack["source_budget"]["max_total_bytes"] = 10
            write_json(pack_file, pack)
            with self.assertRaisesRegex(PublicationError, "total-byte budget"):
                build_pack(root, "writing", Path(temporary) / "out", "a" * 40)


    def test_unmanifested_source_file_blocks_publication(self):
        with tempfile.TemporaryDirectory() as temporary:
            root = Path(temporary) / "repo"
            fixture(root)
            (root / "notebooklm/packs/writing/sources/unlisted.md").write_text("Unlisted source.", encoding="utf-8")
            with self.assertRaisesRegex(PublicationError, "source inventory contains unmanifested"):
                build_pack(root, "writing", Path(temporary) / "out", "a" * 40)

    def test_unmanifested_metadata_file_blocks_publication(self):
        with tempfile.TemporaryDirectory() as temporary:
            root = Path(temporary) / "repo"
            fixture(root)
            write_json(root / "notebooklm/packs/writing/metadata/unlisted.json", {"source_id": "unlisted"})
            with self.assertRaisesRegex(PublicationError, "metadata inventory contains unmanifested"):
                build_pack(root, "writing", Path(temporary) / "out", "a" * 40)

    def test_missing_related_source_reference_blocks_publication(self):
        with tempfile.TemporaryDirectory() as temporary:
            root = Path(temporary) / "repo"
            fixture(root)
            metadata = root / "notebooklm/packs/writing/metadata/wrt-001.json"
            record = json.loads(metadata.read_text(encoding="utf-8"))
            record["related_sources"] = ["missing-source"]
            write_json(metadata, record)
            with self.assertRaisesRegex(PublicationError, "missing related source references"):
                build_pack(root, "writing", Path(temporary) / "out", "a" * 40)


    def test_per_source_word_ceiling_blocks_publication(self):
        with tempfile.TemporaryDirectory() as temporary:
            root = Path(temporary) / "repo"
            fixture(root)
            source_path = root / "notebooklm/packs/writing/sources/wrt-001.md"
            content = "# Large source\n\n" + ("word " * 500001)
            source_path.write_text(content, encoding="utf-8")
            digest = hashlib.sha256(content.encode("utf-8")).hexdigest()
            metadata = root / "notebooklm/packs/writing/metadata/wrt-001.json"
            record = json.loads(metadata.read_text(encoding="utf-8"))
            record["rights"]["content_digest"] = digest
            record["rights"]["scope"]["content_digest"] = digest
            record["content_review"]["content_digest"] = digest
            record["privacy_review"]["content_digest"] = digest
            record["publication_approval"]["content_digest"] = digest
            write_json(metadata, record)
            pack_file = root / "notebooklm/packs/writing/pack.json"
            pack = json.loads(pack_file.read_text(encoding="utf-8"))
            pack["source_budget"]["max_total_words"] = 600000
            write_json(pack_file, pack)
            with self.assertRaisesRegex(PublicationError, "500,000-word source ceiling"):
                build_pack(root, "writing", Path(temporary) / "out", "a" * 40)


    def test_privacy_review_must_be_approved(self):
        with tempfile.TemporaryDirectory() as temporary:
            root = Path(temporary) / "repo"
            fixture(root)
            metadata = root / "notebooklm/packs/writing/metadata/wrt-001.json"
            record = json.loads(metadata.read_text(encoding="utf-8"))
            record["content_origin"] = "third_party"
            record["rights"]["publication_status"] = "approved"
            record["rights"]["evidence_ref"] = "rights-record:WRT-001"
            record["privacy_review"]["status"] = "pending"
            write_json(metadata, record)
            with self.assertRaisesRegex(PublicationError, "privacy review is not approved"):
                build_pack(root, "writing", Path(temporary) / "out", "a" * 40)

    def test_privacy_review_is_bound_to_exact_source_digest(self):
        with tempfile.TemporaryDirectory() as temporary:
            root = Path(temporary) / "repo"
            fixture(root)
            metadata = root / "notebooklm/packs/writing/metadata/wrt-001.json"
            record = json.loads(metadata.read_text(encoding="utf-8"))
            record["content_origin"] = "third_party"
            record["rights"]["publication_status"] = "approved"
            record["publication_approval"]["status"] = "approved"
            record["rights"]["evidence_ref"] = "rights-record:WRT-001"
            record["privacy_review"]["content_digest"] = "0" * 64
            write_json(metadata, record)
            with self.assertRaisesRegex(PublicationError, "privacy review digest does not match"):
                build_pack(root, "writing", Path(temporary) / "out", "a" * 40)

    def test_educational_review_is_bound_to_exact_source_digest(self):
        with tempfile.TemporaryDirectory() as temporary:
            root = Path(temporary) / "repo"
            fixture(root)
            metadata = root / "notebooklm/packs/writing/metadata/wrt-001.json"
            record = json.loads(metadata.read_text(encoding="utf-8"))
            record["content_origin"] = "third_party"
            record["rights"]["publication_status"] = "approved"
            record["publication_approval"]["status"] = "approved"
            record["rights"]["evidence_ref"] = "rights-record:WRT-001"
            record["content_review"]["content_digest"] = "0" * 64
            write_json(metadata, record)
            with self.assertRaisesRegex(PublicationError, "educational review digest does not match"):
                build_pack(root, "writing", Path(temporary) / "out", "a" * 40)


    def test_explicit_private_learner_data_marker_blocks_publication(self):
        with tempfile.TemporaryDirectory() as temporary:
            root = Path(temporary) / "repo"
            fixture(root)
            source_path = root / "notebooklm/packs/writing/sources/wrt-001.md"
            content = "# Practice\n\nPRIVATE_LEARNER_DATA\n"
            source_path.write_text(content, encoding="utf-8")
            digest = hashlib.sha256(content.encode("utf-8")).hexdigest()
            metadata = root / "notebooklm/packs/writing/metadata/wrt-001.json"
            record = json.loads(metadata.read_text(encoding="utf-8"))
            record["rights"]["content_digest"] = digest
            record["rights"]["scope"]["content_digest"] = digest
            record["content_review"]["content_digest"] = digest
            record["privacy_review"]["content_digest"] = digest
            record["publication_approval"]["content_digest"] = digest
            write_json(metadata, record)
            with self.assertRaisesRegex(PublicationError, "explicit private learner data marker"):
                build_pack(root, "writing", Path(temporary) / "out", "a" * 40)


    def test_private_rights_evidence_path_is_rejected(self):
        with tempfile.TemporaryDirectory() as temporary:
            root = Path(temporary) / "repo"
            fixture(root)
            metadata = root / "notebooklm/packs/writing/metadata/wrt-001.json"
            record = json.loads(metadata.read_text(encoding="utf-8"))
            record["rights"]["evidence_ref"] = "/Users/maintainer/private/permission.pdf"
            write_json(metadata, record)
            with self.assertRaisesRegex(PublicationError, "rights.evidence_ref must be"):
                build_pack(root, "writing", Path(temporary) / "out", "a" * 40)

    def test_private_query_parameters_in_public_evidence_url_are_rejected(self):
        with tempfile.TemporaryDirectory() as temporary:
            root = Path(temporary) / "repo"
            fixture(root)
            metadata = root / "notebooklm/packs/writing/metadata/wrt-001.json"
            record = json.loads(metadata.read_text(encoding="utf-8"))
            record["rights"]["evidence_ref"] = "https://example.org/license?token=private"
            write_json(metadata, record)
            with self.assertRaisesRegex(PublicationError, "rights.evidence_ref must be"):
                build_pack(root, "writing", Path(temporary) / "out", "a" * 40)


    def test_speaking_pack_is_original_private_data_free_text_only_and_deterministic(self):
        repository_root = Path(__file__).resolve().parents[1]
        pack_root = repository_root / "notebooklm" / "packs" / "speaking"
        pack = json.loads((pack_root / "pack.json").read_text(encoding="utf-8"))
        self.assertEqual(pack["pack_id"], "speaking")
        self.assertEqual(len(pack["sources"]), 7)
        self.assertIn("text-only", pack["description"].lower())

        combined = []
        for metadata_path in pack["sources"]:
            metadata = json.loads((pack_root / metadata_path).read_text(encoding="utf-8"))
            self.assertEqual(metadata["content_origin"], "original")
            self.assertEqual(metadata["rights"]["license_expression"], "MIT")
            self.assertEqual(metadata["rights"]["scope"]["pack_ids"], ["speaking"])
            self.assertNotIn("derived_from", metadata)
            self.assertNotIn("source_ids", metadata)
            source_path = pack_root / metadata["path"]
            content = source_path.read_text(encoding="utf-8")
            self.assertTrue(source_path.name.endswith(".md"))
            self.assertNotRegex(content, r"\b(?:TR-[0-9]+|YT-[A-Za-z0-9_-]+)\b")
            self.assertNotIn("PRIVATE_LEARNER_DATA", content)
            self.assertEqual(
                hashlib.sha256(content.encode("utf-8")).hexdigest(),
                metadata["rights"]["content_digest"],
            )
            combined.append(content)

        combined_text = "\n".join(combined).lower()
        self.assertIn("part-aware", combined_text)
        self.assertIn("text-only", combined_text)
        self.assertIn("synthetic", combined_text)
        self.assertIn("pronunciation", combined_text)  # explicitly excluded as an audio-only assessment

        with tempfile.TemporaryDirectory() as temporary:
            first = build_pack(
                repository_root, "speaking", Path(temporary) / "first", "a" * 40
            )
            second = build_pack(
                repository_root, "speaking", Path(temporary) / "second", "a" * 40
            )
            self.assertEqual(first["source_count"], 7)
            self.assertEqual(first["manifest_sha256"], second["manifest_sha256"])
            self.assertEqual(
                Path(first["archive"]).read_bytes(),
                Path(second["archive"]).read_bytes(),
            )


    def test_reading_pack_is_original_synthetic_and_deterministic(self):
        repository_root = Path(__file__).resolve().parents[1]
        pack_root = repository_root / "notebooklm" / "packs" / "reading-strategy"
        pack = json.loads((pack_root / "pack.json").read_text(encoding="utf-8"))
        self.assertEqual(pack["pack_id"], "reading-strategy")
        self.assertEqual(len(pack["sources"]), 8)

        combined = []
        for metadata_path in pack["sources"]:
            metadata = json.loads((pack_root / metadata_path).read_text(encoding="utf-8"))
            self.assertEqual(metadata["content_origin"], "original")
            self.assertEqual(metadata["rights"]["license_expression"], "MIT")
            self.assertEqual(metadata["rights"]["scope"]["pack_ids"], ["reading-strategy"])
            self.assertNotIn("derived_from", metadata)
            self.assertNotIn("source_ids", metadata)
            source_path = pack_root / metadata["path"]
            content = source_path.read_text(encoding="utf-8")
            self.assertTrue(source_path.name.endswith(".md"))
            self.assertNotRegex(content, r"\b(?:TR-[0-9]+|YT-[A-Za-z0-9_-]+)\b")
            self.assertEqual(
                hashlib.sha256(content.encode("utf-8")).hexdigest(),
                metadata["rights"]["content_digest"],
            )
            combined.append(content)

        combined_text = "\n".join(combined).lower()
        self.assertIn("synthetic", combined_text)
        self.assertIn("not given", combined_text)
        self.assertIn("yes / no / not given", combined_text)
        self.assertIn("matching sentence endings", combined_text)
        self.assertIn("evidence-first", combined_text)

        with tempfile.TemporaryDirectory() as temporary:
            first = build_pack(
                repository_root, "reading-strategy", Path(temporary) / "first", "b" * 40
            )
            second = build_pack(
                repository_root, "reading-strategy", Path(temporary) / "second", "b" * 40
            )
            self.assertEqual(first["source_count"], 8)
            self.assertEqual(first["manifest_sha256"], second["manifest_sha256"])
            self.assertEqual(
                Path(first["archive"]).read_bytes(),
                Path(second["archive"]).read_bytes(),
            )


    def test_listening_pack_is_text_only_private_data_free_and_deterministic(self):
        repository_root = Path(__file__).resolve().parents[1]
        pack_root = repository_root / "notebooklm" / "packs" / "listening-strategy"
        pack = json.loads((pack_root / "pack.json").read_text(encoding="utf-8"))
        self.assertEqual(pack["pack_id"], "listening-strategy")
        self.assertEqual(len(pack["sources"]), 8)
        self.assertIn("text-only", pack["description"].lower())
        self.assertIn("cannot play", pack["description"].lower())

        combined = []
        for metadata_path in pack["sources"]:
            metadata = json.loads((pack_root / metadata_path).read_text(encoding="utf-8"))
            self.assertEqual(metadata["content_origin"], "original")
            self.assertEqual(metadata["rights"]["license_expression"], "MIT")
            self.assertEqual(metadata["rights"]["scope"]["pack_ids"], ["listening-strategy"])
            self.assertNotIn("derived_from", metadata)
            self.assertNotIn("source_ids", metadata)
            source_path = pack_root / metadata["path"]
            content = source_path.read_text(encoding="utf-8")
            self.assertEqual(source_path.suffix, ".md")
            self.assertNotRegex(content, r"\b(?:TR-[0-9]+|YT-[A-Za-z0-9_-]+)\b")
            self.assertEqual(
                hashlib.sha256(content.encode("utf-8")).hexdigest(),
                metadata["rights"]["content_digest"],
            )
            combined.append(content)

        combined_text = "\n".join(combined).lower()
        self.assertIn("synthetic", combined_text)
        self.assertIn("text-only", combined_text)
        self.assertIn("cannot play, hear, transcribe, or verify audio", combined_text)

        with tempfile.TemporaryDirectory() as temporary:
            first = build_pack(
                repository_root, "listening-strategy", Path(temporary) / "first", "c" * 40
            )
            second = build_pack(
                repository_root, "listening-strategy", Path(temporary) / "second", "c" * 40
            )
            self.assertEqual(first["source_count"], 8)
            self.assertEqual(first["manifest_sha256"], second["manifest_sha256"])
            self.assertEqual(
                Path(first["archive"]).read_bytes(),
                Path(second["archive"]).read_bytes(),
            )


    def test_pronunciation_pack_is_text_only_private_data_free_and_deterministic(self):
        repository_root = Path(__file__).resolve().parents[1]
        pack_root = repository_root / "notebooklm" / "packs" / "pronunciation-practice"
        pack = json.loads((pack_root / "pack.json").read_text(encoding="utf-8"))
        self.assertEqual(pack["pack_id"], "pronunciation-practice")
        self.assertEqual(len(pack["sources"]), 7)
        self.assertIn("text-only", pack["description"].lower())
        self.assertIn("cannot play, hear, transcribe, or evaluate audio", pack["description"].lower())

        combined = []
        for metadata_path in pack["sources"]:
            metadata = json.loads((pack_root / metadata_path).read_text(encoding="utf-8"))
            self.assertEqual(metadata["content_origin"], "original")
            self.assertEqual(metadata["rights"]["license_expression"], "MIT")
            self.assertEqual(metadata["rights"]["scope"]["pack_ids"], ["pronunciation-practice"])
            self.assertNotIn("derived_from", metadata)
            self.assertNotIn("source_ids", metadata)
            source_path = pack_root / metadata["path"]
            content = source_path.read_text(encoding="utf-8")
            self.assertEqual(source_path.suffix, ".md")
            self.assertNotRegex(content, r"\b(?:TR-[0-9]+|YT-[A-Za-z0-9_-]+)\b")
            self.assertEqual(
                hashlib.sha256(content.encode("utf-8")).hexdigest(),
                metadata["rights"]["content_digest"],
            )
            combined.append(content)

        combined_text = "\n".join(combined).lower()
        for feature in ["phoneme", "word stress", "sentence stress", "connected speech", "intonation", "self-monitoring"]:
            self.assertIn(feature, combined_text)
        self.assertIn("synthetic", combined_text)

        with tempfile.TemporaryDirectory() as temporary:
            first = build_pack(
                repository_root, "pronunciation-practice", Path(temporary) / "first", "d" * 40
            )
            second = build_pack(
                repository_root, "pronunciation-practice", Path(temporary) / "second", "d" * 40
            )
            self.assertEqual(first["source_count"], 7)
            self.assertEqual(first["manifest_sha256"], second["manifest_sha256"])
            self.assertEqual(
                Path(first["archive"]).read_bytes(),
                Path(second["archive"]).read_bytes(),
            )


    def test_study_planning_pack_is_original_private_plan_free_and_deterministic(self):
        repository_root = Path(__file__).resolve().parents[1]
        pack_root = repository_root / "notebooklm" / "packs" / "study-planning"
        pack = json.loads((pack_root / "pack.json").read_text(encoding="utf-8"))
        self.assertEqual(pack["pack_id"], "study-planning")
        self.assertEqual(len(pack["sources"]), 7)
        self.assertIn("synthetic", pack["description"].lower())

        combined = []
        for metadata_path in pack["sources"]:
            metadata = json.loads((pack_root / metadata_path).read_text(encoding="utf-8"))
            self.assertEqual(metadata["content_origin"], "original")
            self.assertEqual(metadata["rights"]["license_expression"], "MIT")
            self.assertEqual(metadata["rights"]["scope"]["pack_ids"], ["study-planning"])
            self.assertNotIn("derived_from", metadata)
            self.assertNotIn("source_ids", metadata)
            source_path = pack_root / metadata["path"]
            content = source_path.read_text(encoding="utf-8")
            self.assertEqual(source_path.suffix, ".md")
            self.assertNotRegex(content, r"\b(?:TR-[0-9]+|YT-[A-Za-z0-9_-]+)\b")
            self.assertEqual(
                hashlib.sha256(content.encode("utf-8")).hexdigest(),
                metadata["rights"]["content_digest"],
            )
            combined.append(content)

        combined_text = "\n".join(combined).lower()
        for concept in ["synthetic", "available time", "milestones", "review loops", "missed sessions", "test-day logistics"]:
            self.assertIn(concept, combined_text)

        with tempfile.TemporaryDirectory() as temporary:
            first = build_pack(
                repository_root, "study-planning", Path(temporary) / "first", "e" * 40
            )
            second = build_pack(
                repository_root, "study-planning", Path(temporary) / "second", "e" * 40
            )
            self.assertEqual(first["source_count"], 7)
            self.assertEqual(first["manifest_sha256"], second["manifest_sha256"])
            self.assertEqual(
                Path(first["archive"]).read_bytes(),
                Path(second["archive"]).read_bytes(),
            )


if __name__ == "__main__":
    unittest.main()
