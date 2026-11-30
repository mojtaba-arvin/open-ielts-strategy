import json
import tempfile
import unittest
from contextlib import redirect_stdout
from io import StringIO
from pathlib import Path

from open_ielts_strategy.knowledge_backup import backup_database
from open_ielts_strategy.knowledge_backup_cli import main
from open_ielts_strategy.knowledge_store import KnowledgeStore


class KnowledgeBackupCliTests(unittest.TestCase):
    def test_list_outputs_verified_inventory(self):
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            db = root / "private" / "knowledge.sqlite3"
            with KnowledgeStore(db):
                pass
            directory = root / "backups"
            backup_database(db, directory / "snapshot.sqlite3")
            output = StringIO()
            with redirect_stdout(output):
                self.assertEqual(main(["list", "--directory", str(directory)]), 0)
            payload = json.loads(output.getvalue())
            self.assertEqual(payload["backups"][0]["status"], "verified")

    def test_prune_is_dry_run_unless_apply_is_explicit(self):
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            db = root / "private" / "knowledge.sqlite3"
            with KnowledgeStore(db):
                pass
            directory = root / "backups"
            backup_database(db, directory / "one.sqlite3")
            backup_database(db, directory / "two.sqlite3")
            output = StringIO()
            with redirect_stdout(output):
                self.assertEqual(main(["prune", "--directory", str(directory), "--keep-last", "1"]), 0)
            payload = json.loads(output.getvalue())
            self.assertTrue(payload["dry_run"])
            self.assertEqual(len(payload["delete"]), 1)
            self.assertTrue((directory / "one.sqlite3").exists())
            self.assertTrue((directory / "two.sqlite3").exists())

    def test_invalid_retention_argument_returns_error_without_deleting(self):
        with tempfile.TemporaryDirectory() as tmp:
            directory = Path(tmp) / "backups"
            directory.mkdir()
            errors = StringIO()
            from contextlib import redirect_stderr
            with redirect_stderr(errors):
                self.assertEqual(main(["prune", "--directory", str(directory), "--keep-last", "0", "--apply"]), 2)
            self.assertIn("keep_last", errors.getvalue())


    def test_apply_requires_active_database_path_and_preserves_files(self):
        with tempfile.TemporaryDirectory() as tmp:
            directory = Path(tmp) / "backups"
            directory.mkdir()
            first = directory / "first.sqlite3"
            second = directory / "second.sqlite3"
            import sqlite3
            for path in (first, second):
                with sqlite3.connect(path) as connection:
                    connection.execute("CREATE TABLE probe (value TEXT)")
            errors = StringIO()
            from contextlib import redirect_stderr
            with redirect_stderr(errors):
                self.assertEqual(main(["prune", "--directory", str(directory), "--keep-last", "1", "--apply"]), 2)
            self.assertIn("active_database is required", errors.getvalue())
            self.assertTrue(first.exists())
            self.assertTrue(second.exists())


if __name__ == "__main__":
    unittest.main()
