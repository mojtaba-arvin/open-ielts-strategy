import tempfile
from contextlib import nullcontext
import unittest
import warnings
import zipfile
from types import SimpleNamespace
from pathlib import Path
from unittest.mock import patch

from open_ielts_strategy.document_import import (
    MAX_DOCX_ENTRIES,
    MAX_DOCX_UNCOMPRESSED,
    MAX_PDF_PAGES,
    MAX_PDF_DECODED_STREAM_BYTES,
    MAX_PDF_DECODED_WORK_BYTES,
    MAX_EXTRACTED_CHARS,
    DocumentImportError,
    import_document,
)


class DocumentImportTests(unittest.TestCase):
    def test_text_file_import(self):
        with tempfile.TemporaryDirectory() as tmp:
            path = Path(tmp) / "notes.md"
            path.write_text("# IELTS\nPlan your essay.", encoding="utf-8")
            result = import_document(path)
            self.assertIn("Plan your essay.", result["text"])
            self.assertEqual(result["format"], "md")

    def test_crlf_is_preserved_and_original_file_hash_is_returned(self):
        import hashlib
        with tempfile.TemporaryDirectory() as tmp:
            path = Path(tmp) / "notes.txt"
            original = b"First paragraph.\r\n\r\nSecond paragraph."
            path.write_bytes(original)
            result = import_document(path)
            self.assertEqual(result["text"].encode("utf-8"), original)
            self.assertEqual(result["file_sha256"], hashlib.sha256(original).hexdigest())

    def test_docx_paragraph_extraction(self):
        xml = """<?xml version="1.0" encoding="UTF-8"?>
        <w:document xmlns:w="http://schemas.openxmlformats.org/wordprocessingml/2006/main">
        <w:body><w:p><w:r><w:t>IELTS Writing plan</w:t></w:r></w:p>
        <w:p><w:r><w:t>Practice daily</w:t></w:r></w:p></w:body></w:document>"""
        with tempfile.TemporaryDirectory() as tmp:
            path = Path(tmp) / "notes.docx"
            with zipfile.ZipFile(path, "w") as archive:
                archive.writestr("word/document.xml", xml)
            result = import_document(path)
            self.assertEqual(result["text"], "IELTS Writing plan\n\nPractice daily")

    def test_docx_extraction_stops_at_character_limit(self):
        namespace = "http://schemas.openxmlformats.org/wordprocessingml/2006/main"
        paragraphs = "".join(
            f"<w:p><w:r><w:t>{'x' * 1_000_000}</w:t></w:r></w:p>"
            for _ in range(6)
        )
        xml = (
            f'<w:document xmlns:w="{namespace}"><w:body>'
            f"{paragraphs}</w:body></w:document>"
        )
        with tempfile.TemporaryDirectory() as tmp:
            path = Path(tmp) / "oversized.docx"
            with zipfile.ZipFile(path, "w", compression=zipfile.ZIP_DEFLATED) as archive:
                archive.writestr("word/document.xml", xml)
            with self.assertRaisesRegex(DocumentImportError, "5-million-character limit"):
                import_document(path)

    def test_macro_docx_rejected(self):
        xml = "<w:document xmlns:w='http://schemas.openxmlformats.org/wordprocessingml/2006/main'/>"
        with tempfile.TemporaryDirectory() as tmp:
            path = Path(tmp) / "macro.docx"
            with zipfile.ZipFile(path, "w") as archive:
                archive.writestr("word/document.xml", xml)
                archive.writestr("word/vbaProject.bin", b"macro")
            with self.assertRaises(DocumentImportError):
                import_document(path)

    def test_docx_with_duplicate_archive_members_is_rejected(self):
        xml = "duplicate"
        with tempfile.TemporaryDirectory() as tmp:
            path = Path(tmp) / "duplicate-member.docx"
            with warnings.catch_warnings():
                warnings.simplefilter("ignore", UserWarning)
                with zipfile.ZipFile(path, "w") as archive:
                    archive.writestr("word/document.xml", xml)
                    archive.writestr("word/document.xml", xml)
            with self.assertRaisesRegex(DocumentImportError, "duplicate entries"):
                import_document(path)

    def test_malformed_docx_zip_is_normalized(self):
        with tempfile.TemporaryDirectory() as tmp:
            path = Path(tmp) / "broken.docx"
            path.write_bytes(b"not a zip archive")
            with self.assertRaises(DocumentImportError):
                import_document(path)

    def test_docx_corrupt_member_crc_is_normalized(self):
        xml = (
            "<w:document xmlns:w='http://schemas.openxmlformats.org/wordprocessingml/2006/main'>"
            "<w:body><w:p><w:r><w:t>Alpha</w:t></w:r></w:p></w:body></w:document>"
        )
        with tempfile.TemporaryDirectory() as tmp:
            path = Path(tmp) / "corrupt-crc.docx"
            with zipfile.ZipFile(path, "w", compression=zipfile.ZIP_STORED) as archive:
                archive.writestr("word/document.xml", xml)

            with zipfile.ZipFile(path) as archive:
                info = archive.getinfo("word/document.xml")
            data_offset = info.header_offset + 30 + len(info.filename.encode()) + len(info.extra)
            with path.open("r+b") as handle:
                handle.seek(data_offset)
                payload = bytearray(handle.read(info.compress_size))
                index = payload.index(b"Alpha")
                payload[index] = ord("B")
                handle.seek(data_offset)
                handle.write(payload)

            with self.assertRaisesRegex(DocumentImportError, "invalid or unreadable DOCX"):
                import_document(path)

    def test_malformed_docx_xml_is_normalized(self):
        with tempfile.TemporaryDirectory() as tmp:
            path = Path(tmp) / "broken-xml.docx"
            with zipfile.ZipFile(path, "w") as archive:
                archive.writestr("word/document.xml", b"<w:document>")
            with self.assertRaises(DocumentImportError):
                import_document(path)

    def test_unreadable_docx_entry_is_normalized(self):
        xml = "<w:document xmlns:w='http://schemas.openxmlformats.org/wordprocessingml/2006/main'/>"
        with tempfile.TemporaryDirectory() as tmp:
            path = Path(tmp) / "unreadable.docx"
            with zipfile.ZipFile(path, "w") as archive:
                archive.writestr("word/document.xml", xml)
            with patch("open_ielts_strategy.document_import.zipfile.ZipFile.open",
                       side_effect=RuntimeError("encrypted ZIP entry")):
                with self.assertRaises(DocumentImportError):
                    import_document(path)

    def test_pdf_extraction_stops_when_text_limit_is_exceeded(self):
        class Page:
            def __init__(self, text):
                self.text = text
                self.calls = 0
                self.completed = False

            def extract_text(self, visitor_operand_before=None, visitor_text=None):
                self.calls += 1
                if visitor_operand_before is not None:
                    # pypdf catches Exception around XObject decoding; the
                    # internal abort signal must escape that handler.
                    try:
                        visitor_operand_before(b"Tj", [self.text], None, None)
                    except Exception:
                        pass
                if visitor_text is not None:
                    visitor_text(self.text, None, None, None, None)
                self.completed = True
                return self.text

        first = Page("x" * 5_000_001)
        second = Page("must not be extracted")

        class Reader:
            is_encrypted = False
            pages = [first, second]

            def __init__(self, path, strict):
                pass

        with tempfile.TemporaryDirectory() as tmp:
            path = Path(tmp) / "large-text.pdf"
            path.write_bytes(b"%PDF")
            with patch.dict("sys.modules", {"pypdf": SimpleNamespace(PdfReader=Reader, apply_configuration=lambda **kwargs: nullcontext(kwargs))}):
                with self.assertRaises(DocumentImportError):
                    import_document(path)

        self.assertEqual(first.calls, 1)
        self.assertFalse(first.completed)
        self.assertEqual(second.calls, 0)

    def test_pdf_text_budget_guard_covers_all_text_showing_operators(self):
        oversized = "x" * 5_000_001
        cases = (
            (b"Tj", [oversized]),
            (b"TJ", [[oversized]]),
            (b"'", [oversized]),
            (b'"', [0, 0, oversized]),
        )
        for operator, operands in cases:
            with self.subTest(operator=operator):
                class Page:
                    completed = False

                    def extract_text(self, visitor_operand_before=None, visitor_text=None):
                        try:
                            visitor_operand_before(operator, operands, None, None)
                        except Exception:
                            pass
                        self.completed = True
                        return "unexpected completion"

                page = Page()

                class Reader:
                    is_encrypted = False
                    pages = [page]

                    def __init__(self, path, strict):
                        pass

                with tempfile.TemporaryDirectory() as tmp:
                    path = Path(tmp) / "oversized-operator.pdf"
                    path.write_bytes(b"%PDF")
                    with patch.dict("sys.modules", {"pypdf": SimpleNamespace(PdfReader=Reader, apply_configuration=lambda **kwargs: nullcontext(kwargs))}):
                        with self.assertRaisesRegex(DocumentImportError, "5-million-character limit"):
                            import_document(path)
                self.assertFalse(page.completed)

    def test_pdf_decoded_text_visitor_is_a_separate_budget_backstop(self):
        oversized = "x" * 5_000_001

        class Page:
            completed = False

            def extract_text(self, visitor_operand_before=None, visitor_text=None):
                visitor_operand_before(b"Tj", ["small"], None, None)
                try:
                    visitor_text(oversized, None, None, None, None)
                except Exception:
                    pass
                self.completed = True
                return "unexpected completion"

        page = Page()

        class Reader:
            is_encrypted = False
            pages = [page]

            def __init__(self, path, strict):
                pass

        with tempfile.TemporaryDirectory() as tmp:
            path = Path(tmp) / "oversized-decoded-text.pdf"
            path.write_bytes(b"%PDF")
            with patch.dict("sys.modules", {"pypdf": SimpleNamespace(PdfReader=Reader, apply_configuration=lambda **kwargs: nullcontext(kwargs))}):
                with self.assertRaisesRegex(DocumentImportError, "5-million-character limit"):
                    import_document(path)
        self.assertFalse(page.completed)

    def test_pdf_exact_output_limit_accounts_for_page_separators(self):
        class Page:
            def __init__(self, text):
                self.text = text

            def extract_text(self, visitor_operand_before=None, visitor_text=None):
                if visitor_operand_before is not None:
                    visitor_operand_before(b"Tj", [self.text], None, None)
                if visitor_text is not None:
                    visitor_text(self.text, None, None, None, None)
                return self.text

        class Reader:
            is_encrypted = False
            pages = [Page("x" * 2_499_999), Page(" "), Page("y" * 2_499_999)]

            def __init__(self, path, strict):
                pass

        with tempfile.TemporaryDirectory() as tmp:
            path = Path(tmp) / "at-limit.pdf"
            path.write_bytes(b"%PDF")
            with patch.dict("sys.modules", {"pypdf": SimpleNamespace(PdfReader=Reader, apply_configuration=lambda **kwargs: nullcontext(kwargs))}):
                result = import_document(path)

        self.assertEqual(result["characters"], 5_000_000)
        self.assertTrue(result["text"].startswith("x"))
        self.assertTrue(result["text"].endswith("y"))

    def test_encrypted_pdf_is_rejected_before_page_extraction(self):
        class Page:
            def extract_text(self, visitor_operand_before=None, visitor_text=None):
                raise AssertionError("encrypted PDF pages must not be extracted")

        class Reader:
            is_encrypted = True
            pages = [Page()]

            def __init__(self, path, strict):
                pass

        with tempfile.TemporaryDirectory() as tmp:
            path = Path(tmp) / "encrypted.pdf"
            path.write_bytes(b"%PDF")
            with patch.dict("sys.modules", {"pypdf": SimpleNamespace(PdfReader=Reader, apply_configuration=lambda **kwargs: nullcontext(kwargs))}):
                with self.assertRaisesRegex(DocumentImportError, "encrypted"):
                    import_document(path)

    def test_installed_pypdf_accepts_the_importer_resource_profile(self):
        try:
            import pypdf
        except ImportError:
            self.skipTest("optional pypdf dependency is not installed")

        with pypdf.apply_configuration(
            maximum_declared_stream_length=MAX_PDF_DECODED_STREAM_BYTES,
            array_based_stream_maximum_output_length=MAX_PDF_DECODED_STREAM_BYTES,
            jbig2_maximum_output_length=MAX_PDF_DECODED_STREAM_BYTES,
            lzw_maximum_output_length=MAX_PDF_DECODED_STREAM_BYTES,
            run_length_maximum_output_length=MAX_PDF_DECODED_STREAM_BYTES,
            zlib_maximum_output_length=MAX_PDF_DECODED_STREAM_BYTES,
            brotli_maximum_output_length=MAX_PDF_DECODED_STREAM_BYTES,
            image_maximum_buffer_size=MAX_PDF_DECODED_STREAM_BYTES,
            stream_decoding_work_maximum_length=MAX_PDF_DECODED_WORK_BYTES,
        ):
            configuration = pypdf.get_configuration()
            self.assertEqual(configuration.zlib_maximum_output_length, MAX_PDF_DECODED_STREAM_BYTES)
            self.assertEqual(configuration.stream_decoding_work_maximum_length, MAX_PDF_DECODED_WORK_BYTES)

    def test_pdf_parser_decompression_limits_are_applied_per_import(self):
        configurations = []

        class Page:
            def extract_text(self, visitor_operand_before=None, visitor_text=None):
                if visitor_operand_before is not None:
                    visitor_operand_before(b"Tj", ["bounded"], None, None)
                if visitor_text is not None:
                    visitor_text("bounded", None, None, None, None)
                return "bounded"

        class Reader:
            is_encrypted = False
            pages = [Page()]

            def __init__(self, path, strict):
                pass

        def apply_configuration(**kwargs):
            configurations.append(kwargs)
            return nullcontext()

        module = SimpleNamespace(PdfReader=Reader, apply_configuration=apply_configuration)
        with tempfile.TemporaryDirectory() as tmp:
            path = Path(tmp) / "bounded.pdf"
            path.write_bytes(b"%PDF")
            with patch.dict("sys.modules", {"pypdf": module}):
                result = import_document(path)

        self.assertEqual(result["text"], "bounded")
        self.assertEqual(len(configurations), 1)
        limits = configurations[0]
        self.assertEqual(limits["maximum_declared_stream_length"], MAX_PDF_DECODED_STREAM_BYTES)
        self.assertEqual(limits["zlib_maximum_output_length"], MAX_PDF_DECODED_STREAM_BYTES)
        self.assertEqual(limits["lzw_maximum_output_length"], MAX_PDF_DECODED_STREAM_BYTES)
        self.assertEqual(limits["run_length_maximum_output_length"], MAX_PDF_DECODED_STREAM_BYTES)
        self.assertEqual(limits["stream_decoding_work_maximum_length"], MAX_PDF_DECODED_WORK_BYTES)

    def test_pdf_parser_failures_are_normalized(self):
        class Reader:
            is_encrypted = False
            pages = []

            def __init__(self, path, strict):
                raise RuntimeError("malformed PDF internals")

        with tempfile.TemporaryDirectory() as tmp:
            path = Path(tmp) / "broken.pdf"
            path.write_bytes(b"%PDF")
            with patch.dict("sys.modules", {"pypdf": SimpleNamespace(PdfReader=Reader, apply_configuration=lambda **kwargs: nullcontext(kwargs))}):
                with self.assertRaisesRegex(DocumentImportError, "PDF parsing failed"):
                    import_document(path)

    def test_unsupported_extension_rejected(self):
        with tempfile.TemporaryDirectory() as tmp:
            path = Path(tmp) / "video.mp4"
            path.write_bytes(b"data")
            with self.assertRaises(DocumentImportError):
                import_document(path)

    def test_docx_entry_count_limit_is_checked_before_xml_read(self):
        xml = "<w:document xmlns:w='http://schemas.openxmlformats.org/wordprocessingml/2006/main'/>"
        with tempfile.TemporaryDirectory() as tmp:
            path = Path(tmp) / "too-many-entries.docx"
            with zipfile.ZipFile(path, "w") as archive:
                archive.writestr("word/document.xml", xml)
            infos = [SimpleNamespace(filename="word/document.xml", file_size=len(xml))]
            infos.extend(
                SimpleNamespace(filename=f"extra/{index}", file_size=0)
                for index in range(MAX_DOCX_ENTRIES)
            )
            with patch("open_ielts_strategy.document_import.zipfile.ZipFile.infolist",
                       return_value=infos):
                with self.assertRaisesRegex(DocumentImportError, "expansion limits"):
                    import_document(path)

    def test_docx_uncompressed_size_limit_is_checked_before_xml_read(self):
        xml = "<w:document xmlns:w='http://schemas.openxmlformats.org/wordprocessingml/2006/main'/>"
        with tempfile.TemporaryDirectory() as tmp:
            path = Path(tmp) / "oversized-expansion.docx"
            with zipfile.ZipFile(path, "w") as archive:
                archive.writestr("word/document.xml", xml)
            infos = [SimpleNamespace(
                filename="word/document.xml",
                file_size=MAX_DOCX_UNCOMPRESSED + 1,
            )]
            with patch("open_ielts_strategy.document_import.zipfile.ZipFile.infolist",
                       return_value=infos):
                with self.assertRaisesRegex(DocumentImportError, "expansion limits"):
                    import_document(path)

    def test_pdf_page_limit_is_checked_before_page_extraction(self):
        class Page:
            def extract_text(self, visitor_operand_before=None, visitor_text=None):
                raise AssertionError("over-limit PDF pages must not be extracted")

        class Reader:
            is_encrypted = False
            pages = [Page() for _ in range(MAX_PDF_PAGES + 1)]

            def __init__(self, path, strict):
                pass

        with tempfile.TemporaryDirectory() as tmp:
            path = Path(tmp) / "too-many-pages.pdf"
            path.write_bytes(b"%PDF")
            with patch.dict("sys.modules", {"pypdf": SimpleNamespace(PdfReader=Reader, apply_configuration=lambda **kwargs: nullcontext(kwargs))}):
                with self.assertRaisesRegex(DocumentImportError, "300-page limit"):
                    import_document(path)


    def test_text_import_rejects_output_over_limit_without_reading_whole_file(self):
        with tempfile.TemporaryDirectory() as tmp:
            path = Path(tmp) / "oversized.txt"
            path.write_text("x" * 32, encoding="utf-8")
            with patch("open_ielts_strategy.document_import.MAX_EXTRACTED_CHARS", 8):
                with patch.object(Path, "read_bytes", side_effect=AssertionError("whole-file read")):
                    with self.assertRaisesRegex(DocumentImportError, "5-million-character limit"):
                        import_document(path)

    def test_text_import_hashes_original_bytes_without_path_read_bytes(self):
        import hashlib
        with tempfile.TemporaryDirectory() as tmp:
            path = Path(tmp) / "notes.txt"
            original = b"First line.\\r\\nSecond line."
            path.write_bytes(original)
            with patch.object(Path, "read_bytes", side_effect=AssertionError("whole-file read")):
                result = import_document(path)
        self.assertEqual(result["file_sha256"], hashlib.sha256(original).hexdigest())

    def test_malformed_docx_mutation_corpus_is_normalized(self):
        # Deterministic parser smoke-fuzzing: malformed local inputs must fail
        # through the public error contract rather than leaking ZIP exceptions.
        with tempfile.TemporaryDirectory() as tmp:
            for index in range(32):
                path = Path(tmp) / f"mutated-{index}.docx"
                path.write_bytes(bytes([index + 1]) * (257 + index))
                with self.subTest(index=index):
                    with self.assertRaises(DocumentImportError):
                        import_document(path)

    def test_pdf_page_extraction_failures_are_normalized(self):
        class Page:
            def extract_text(self, visitor_operand_before=None, visitor_text=None):
                raise RuntimeError("malformed page content")

        class Reader:
            is_encrypted = False
            pages = [Page()]

            def __init__(self, path, strict):
                pass

        with tempfile.TemporaryDirectory() as tmp:
            path = Path(tmp) / "broken-page.pdf"
            path.write_bytes(b"%PDF")
            with patch.dict("sys.modules", {"pypdf": SimpleNamespace(PdfReader=Reader, apply_configuration=lambda **kwargs: nullcontext(kwargs))}):
                with self.assertRaisesRegex(DocumentImportError, "PDF parsing failed"):
                    import_document(path)


    def test_pdf_import_restores_pypdf_configuration_after_success(self):
        try:
            import pypdf
        except ImportError:
            self.skipTest("optional pypdf dependency is not installed")

        original = pypdf.get_configuration()
        observed = []

        def inspect_configuration(reader_class, path):
            observed.append(pypdf.get_configuration())
            return "bounded PDF text"

        with tempfile.TemporaryDirectory() as tmp:
            path = Path(tmp) / "configuration-success.pdf"
            path.write_bytes(b"%PDF")
            with patch("open_ielts_strategy.document_import._extract_pdf_text",
                       side_effect=inspect_configuration):
                result = import_document(path)

        self.assertEqual(result["text"], "bounded PDF text")
        self.assertEqual(len(observed), 1)
        self.assertEqual(
            observed[0].maximum_declared_stream_length,
            MAX_PDF_DECODED_STREAM_BYTES,
        )
        self.assertEqual(
            observed[0].stream_decoding_work_maximum_length,
            MAX_PDF_DECODED_WORK_BYTES,
        )
        self.assertEqual(pypdf.get_configuration(), original)

    def test_pdf_import_restores_pypdf_configuration_after_parser_failure(self):
        try:
            import pypdf
        except ImportError:
            self.skipTest("optional pypdf dependency is not installed")

        original = pypdf.get_configuration()
        observed = []

        def fail_after_observing_configuration(reader_class, path):
            observed.append(pypdf.get_configuration())
            raise RuntimeError("synthetic parser failure")

        with tempfile.TemporaryDirectory() as tmp:
            path = Path(tmp) / "configuration-failure.pdf"
            path.write_bytes(b"%PDF")
            with patch("open_ielts_strategy.document_import._extract_pdf_text",
                       side_effect=fail_after_observing_configuration):
                with self.assertRaisesRegex(DocumentImportError, "PDF parsing failed"):
                    import_document(path)

        self.assertEqual(len(observed), 1)
        self.assertEqual(
            observed[0].maximum_declared_stream_length,
            MAX_PDF_DECODED_STREAM_BYTES,
        )
        self.assertEqual(
            observed[0].stream_decoding_work_maximum_length,
            MAX_PDF_DECODED_WORK_BYTES,
        )
        self.assertEqual(pypdf.get_configuration(), original)

    def test_synthetic_pdf_and_deterministic_mutation_corpus(self):
        # Exercise the real optional parser with a tiny original PDF fixture.
        # Mutations are deterministic and bounded; no external corpus is used.
        try:
            import pypdf  # noqa: F401
        except ImportError:
            self.skipTest("optional pypdf dependency is not installed")

        import random

        content = b"BT /F1 12 Tf 10 30 Td (Synthetic PDF fixture) Tj ET"
        objects = [
            b"<< /Type /Catalog /Pages 2 0 R >>",
            b"<< /Type /Pages /Kids [3 0 R] /Count 1 >>",
            b"<< /Type /Page /Parent 2 0 R /MediaBox [0 0 72 72] "
            b"/Resources << /Font << /F1 4 0 R >> >> /Contents 5 0 R >>",
            b"<< /Type /Font /Subtype /Type1 /BaseFont /Helvetica >>",
            b"<< /Length " + str(len(content)).encode("ascii") + b" >>\nstream\n"
            + content + b"\nendstream",
        ]
        pdf = bytearray(b"%PDF-1.4\n")
        offsets = [0]
        for index, obj in enumerate(objects, start=1):
            offsets.append(len(pdf))
            pdf.extend(f"{index} 0 obj\n".encode("ascii"))
            pdf.extend(obj)
            pdf.extend(b"\nendobj\n")
        xref_offset = len(pdf)
        pdf.extend(b"xref\n0 6\n0000000000 65535 f \n")
        for offset in offsets[1:]:
            pdf.extend(f"{offset:010d} 00000 n \n".encode("ascii"))
        pdf.extend(
            b"trailer\n<< /Size 6 /Root 1 0 R >>\nstartxref\n"
            + str(xref_offset).encode("ascii") + b"\n%%EOF\n"
        )
        original_pdf = bytes(pdf)

        with tempfile.TemporaryDirectory() as tmp:
            valid_path = Path(tmp) / "synthetic-valid.pdf"
            valid_path.write_bytes(original_pdf)
            valid_result = import_document(valid_path)
            self.assertIn("Synthetic PDF fixture", valid_result["text"])

            mutations = [
                original_pdf[:1],
                original_pdf[:4],
                original_pdf[: len(original_pdf) // 2],
                original_pdf[:-1],
                original_pdf[:xref_offset],
                original_pdf.replace(b"startxref", b"startxreF", 1),
                original_pdf.replace(b"trailer", b"traileR", 1),
                original_pdf.replace(b"/Root", b"/RooX", 1),
                original_pdf.replace(b"/Type /Page", b"/Type /Paxe", 1),
                original_pdf.replace(b"endobj", b"endobX", 1),
            ]
            rng = random.Random(236)
            for _ in range(24):
                mutated = bytearray(original_pdf)
                position = rng.randrange(len(mutated))
                mutated[position] ^= rng.randrange(1, 256)
                mutations.append(bytes(mutated))

            for index, payload in enumerate(mutations):
                with self.subTest(mutation=index):
                    path = Path(tmp) / f"mutated-{index}.pdf"
                    path.write_bytes(payload)
                    try:
                        result = import_document(path)
                    except DocumentImportError:
                        continue
                    self.assertIsInstance(result["text"], str)
                    self.assertLessEqual(result["characters"], MAX_EXTRACTED_CHARS)
                    self.assertEqual(len(result["file_sha256"]), 64)

