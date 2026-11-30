import json
import os
import sqlite3
import tempfile
import unittest
from pathlib import Path

from open_ielts_strategy.knowledge_backup import (
    apply_retention,
    backup_database,
    inventory_backups,
    plan_retention,
    restore_database,
    verify_backup,
)
from open_ielts_strategy.knowledge_store import KnowledgeStore


class KnowledgeBackupTests(unittest.TestCase):
    def test_backup_and_restore_preserve_library(self):
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            db = root / "private" / "knowledge.sqlite3"
            with KnowledgeStore(db) as store:
                store.ingest_text("My original IELTS strategy note.", title="Private")
            backup = root / "backups" / "library.sqlite3"
            self.assertEqual(backup_database(db, backup)["integrity"], "ok")
            restored = root / "restore" / "knowledge.sqlite3"
            self.assertEqual(restore_database(backup, restored)["integrity"], "ok")
            with KnowledgeStore(restored) as store:
                self.assertEqual(store.list_sources()[0]["title"], "Private")
            if os.name != "nt":
                self.assertEqual(backup.parent.stat().st_mode & 0o777, 0o700)
                self.assertEqual(restored.parent.stat().st_mode & 0o777, 0o700)
                self.assertEqual(backup.stat().st_mode & 0o777, 0o600)
                self.assertEqual(restored.stat().st_mode & 0o777, 0o600)

    def test_backup_and_restore_do_not_change_existing_directory_permissions(self):
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            shared = root / "shared"
            shared.mkdir(mode=0o755)
            if os.name != "nt":
                shared.chmod(0o755)
            db = root / "private" / "knowledge.sqlite3"
            with KnowledgeStore(db):
                pass

            backup = shared / "backup.sqlite3"
            backup_database(db, backup)
            restored = shared / "restored.sqlite3"
            restore_database(backup, restored)

            if os.name != "nt":
                self.assertEqual(shared.stat().st_mode & 0o777, 0o755)

    def test_failed_backup_removes_reserved_destination(self):
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            invalid_source = root / "invalid.sqlite3"
            invalid_source.write_bytes(b"not a SQLite database")
            destination = root / "backups" / "copy.sqlite3"

            with self.assertRaises(sqlite3.DatabaseError):
                backup_database(invalid_source, destination)

            self.assertFalse(destination.exists())
            self.assertTrue(invalid_source.exists())

    def test_backup_refuses_overwrite_and_same_path(self):
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            db = root / "private" / "knowledge.sqlite3"
            with KnowledgeStore(db):
                pass
            backup = root / "backups" / "copy.sqlite3"
            backup_database(db, backup)
            with self.assertRaises(FileExistsError):
                backup_database(db, backup)
            with self.assertRaises(ValueError):
                backup_database(db, db)

    def test_backup_refuses_dangling_symlink_destination(self):
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            db = root / "private" / "knowledge.sqlite3"
            with KnowledgeStore(db):
                pass
            backup_dir = root / "backups"
            backup_dir.mkdir()
            destination = backup_dir / "backup.sqlite3"
            target = root / "outside.sqlite3"
            try:
                destination.symlink_to(target)
            except (NotImplementedError, OSError) as exc:
                self.skipTest(f"symlink creation is unavailable: {exc}")

            with self.assertRaises(FileExistsError):
                backup_database(db, destination)
            self.assertTrue(destination.is_symlink())
            self.assertFalse(target.exists())

    def test_restore_refuses_dangling_symlink_destination(self):
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            db = root / "private" / "knowledge.sqlite3"
            with KnowledgeStore(db):
                pass
            backup = root / "backups" / "backup.sqlite3"
            backup_database(db, backup)
            restore_dir = root / "restore"
            restore_dir.mkdir()
            destination = restore_dir / "knowledge.sqlite3"
            target = root / "outside.sqlite3"
            try:
                destination.symlink_to(target)
            except (NotImplementedError, OSError) as exc:
                self.skipTest(f"symlink creation is unavailable: {exc}")

            with self.assertRaises(FileExistsError):
                restore_database(backup, destination)
            self.assertTrue(destination.is_symlink())
            self.assertFalse(target.exists())

    def test_restore_rejects_invalid_backup_before_creating_destination(self):
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            invalid_backup = root / "invalid.sqlite3"
            invalid_backup.write_bytes(b"not a SQLite database")
            destination = root / "restore" / "knowledge.sqlite3"

            with self.assertRaisesRegex(ValueError, "verification failed"):
                restore_database(invalid_backup, destination)

            self.assertFalse(destination.exists())
            self.assertTrue(invalid_backup.exists())

    def test_backup_captures_committed_wal_data_and_restores_it(self):
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            source = root / "private" / "knowledge.sqlite3"
            source.parent.mkdir()
            with sqlite3.connect(source) as connection:
                self.assertEqual(connection.execute("PRAGMA journal_mode=WAL").fetchone()[0], "wal")
                connection.execute("CREATE TABLE recovery_probe (value TEXT NOT NULL)")
                connection.execute("INSERT INTO recovery_probe VALUES (?)", ("committed-in-wal",))
                connection.commit()

            # The committed row is deliberately not checkpointed before backup.
            backup = root / "backups" / "wal-snapshot.sqlite3"
            result = backup_database(source, backup)
            self.assertEqual(result["integrity"], "ok")

            restored = root / "restore" / "knowledge.sqlite3"
            restore_result = restore_database(backup, restored)
            self.assertEqual(restore_result["integrity"], "ok")
            with sqlite3.connect(restored) as connection:
                self.assertEqual(
                    connection.execute("SELECT value FROM recovery_probe").fetchone()[0],
                    "committed-in-wal",
                )
                self.assertEqual(connection.execute("PRAGMA integrity_check").fetchone()[0], "ok")

            # A backup is a snapshot; creating it must not mutate the live source.
            with sqlite3.connect(source) as connection:
                self.assertEqual(
                    connection.execute("SELECT value FROM recovery_probe").fetchone()[0],
                    "committed-in-wal",
                )
                self.assertEqual(connection.execute("PRAGMA integrity_check").fetchone()[0], "ok")


    def test_backup_manifest_contains_only_verification_metadata(self):
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            db = root / "private" / "knowledge.sqlite3"
            with KnowledgeStore(db):
                pass
            backup = root / "backups" / "snapshot.sqlite3"
            result = backup_database(db, backup)
            manifest = json.loads(Path(result["manifest_path"]).read_text(encoding="utf-8"))
            self.assertEqual(manifest["schema_version"], 1)
            self.assertEqual(manifest["format"], "sqlite-online-backup")
            self.assertEqual(manifest["integrity"], "ok")
            self.assertEqual(manifest["size_bytes"], backup.stat().st_size)
            self.assertEqual(len(manifest["sha256"]), 64)
            self.assertNotIn(str(db), json.dumps(manifest))
            self.assertEqual(verify_backup(backup)["status"], "verified")

    def test_restore_rejects_tampered_backup_before_creating_destination(self):
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            db = root / "private" / "knowledge.sqlite3"
            with KnowledgeStore(db):
                pass
            backup = root / "backups" / "snapshot.sqlite3"
            backup_database(db, backup)
            with backup.open("ab") as stream:
                stream.write(b"tampered")
            self.assertEqual(verify_backup(backup)["status"], "invalid")
            destination = root / "restore" / "knowledge.sqlite3"
            with self.assertRaisesRegex(ValueError, "verification failed"):
                restore_database(backup, destination)
            self.assertFalse(destination.exists())

    def test_invalid_manifest_is_not_treated_as_legacy_backup(self):
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            db = root / "private" / "knowledge.sqlite3"
            with KnowledgeStore(db):
                pass
            backup = root / "backups" / "snapshot.sqlite3"
            result = backup_database(db, backup)
            Path(result["manifest_path"]).write_text("{broken", encoding="utf-8")
            self.assertEqual(verify_backup(backup)["status"], "invalid")
            with self.assertRaises(ValueError):
                restore_database(backup, root / "restore" / "copy.sqlite3")

    def test_legacy_backup_without_manifest_remains_restorable_and_is_labelled(self):
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            legacy = root / "backups" / "legacy.sqlite3"
            legacy.parent.mkdir()
            with sqlite3.connect(legacy) as connection:
                connection.execute("CREATE TABLE probe (value TEXT)")
                connection.execute("INSERT INTO probe VALUES ('legacy')")
            self.assertEqual(verify_backup(legacy)["status"], "legacy")
            result = restore_database(legacy, root / "restore" / "copy.sqlite3")
            self.assertEqual(result["backup_verification"], "legacy")

    def test_retention_defaults_to_plan_and_apply_keeps_requested_count(self):
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            db = root / "private" / "knowledge.sqlite3"
            with KnowledgeStore(db):
                pass
            directory = root / "backups"
            backups = []
            for name in ("one", "two", "three"):
                path = directory / f"{name}.sqlite3"
                backup_database(db, path)
                backups.append(path)
            plan = plan_retention(directory, keep_last=2)
            self.assertTrue(plan["dry_run"])
            self.assertEqual(len(plan["delete"]), 1)
            self.assertTrue(all(path.exists() for path in backups))
            applied = apply_retention(directory, keep_last=2, active_database=db)
            self.assertFalse(applied["dry_run"])
            self.assertEqual(len(applied["removed"]), 1)
            remaining = inventory_backups(directory)
            self.assertEqual(len(remaining), 2)
            self.assertTrue(all(item["status"] == "verified" for item in remaining))

    def test_retention_never_deletes_active_database_or_last_backup(self):
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            directory = root / "backups"
            directory.mkdir()
            active = directory / "active.sqlite3"
            with sqlite3.connect(active) as connection:
                connection.execute("CREATE TABLE probe (value TEXT)")
            other = directory / "other.sqlite3"
            with sqlite3.connect(other) as connection:
                connection.execute("CREATE TABLE probe (value TEXT)")
            plan = plan_retention(directory, keep_last=1, active_database=active)
            self.assertEqual(plan["protected_active_database"], [str(active)])
            self.assertEqual(plan["delete"], [])
            result = apply_retention(directory, keep_last=1, active_database=active)
            self.assertEqual(result["removed"], [])
            self.assertTrue(active.exists())
            self.assertTrue(other.exists())

    def test_retention_ignores_invalid_and_non_backup_files_and_requires_minimum_one(self):
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            directory = root / "backups"
            directory.mkdir()
            (directory / "notes.txt").write_text("not a backup", encoding="utf-8")
            invalid = directory / "broken.sqlite3"
            invalid.write_bytes(b"not sqlite")
            self.assertEqual(len(inventory_backups(directory)), 1)
            self.assertEqual(inventory_backups(directory)[0]["status"], "invalid")
            with self.assertRaises(ValueError):
                plan_retention(directory, keep_last=0)
            result = apply_retention(directory, keep_last=1, active_database=root / "private" / "knowledge.sqlite3")
            self.assertEqual(result["removed"], [])
            self.assertTrue(invalid.exists())
            self.assertTrue((directory / "notes.txt").exists())

    def test_retention_does_not_follow_or_delete_symlink_backups(self):
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            directory = root / "backups"
            directory.mkdir()
            target = root / "outside.sqlite3"
            with sqlite3.connect(target) as connection:
                connection.execute("CREATE TABLE probe (value TEXT)")
            link = directory / "linked.sqlite3"
            try:
                link.symlink_to(target)
            except (NotImplementedError, OSError) as exc:
                self.skipTest(f"symlink creation is unavailable: {exc}")
            result = apply_retention(directory, keep_last=1, active_database=root / "private" / "knowledge.sqlite3")
            self.assertEqual(result["removed"], [])
            self.assertTrue(link.is_symlink())
            self.assertTrue(target.exists())


    def test_backup_refuses_existing_manifest_and_removes_partial_backup(self):
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            db = root / "private" / "knowledge.sqlite3"
            with KnowledgeStore(db):
                pass
            backup = root / "backups" / "snapshot.sqlite3"
            backup.parent.mkdir()
            manifest = Path(str(backup) + ".manifest.json")
            manifest.write_text("owner data", encoding="utf-8")
            with self.assertRaises(FileExistsError):
                backup_database(db, backup)
            self.assertFalse(backup.exists())
            self.assertEqual(manifest.read_text(encoding="utf-8"), "owner data")

    def test_symlinked_manifest_invalidates_backup_and_is_preserved_by_retention(self):
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            db = root / "private" / "knowledge.sqlite3"
            with KnowledgeStore(db):
                pass
            directory = root / "backups"
            backup = directory / "snapshot.sqlite3"
            backup_database(db, backup)
            manifest = Path(str(backup) + ".manifest.json")
            outside = root / "outside.json"
            outside.write_text("{}", encoding="utf-8")
            manifest.unlink()
            try:
                manifest.symlink_to(outside)
            except (NotImplementedError, OSError) as exc:
                self.skipTest(f"symlink creation is unavailable: {exc}")
            self.assertEqual(verify_backup(backup)["status"], "invalid")
            result = apply_retention(directory, keep_last=1, active_database=root / "private" / "knowledge.sqlite3")
            self.assertEqual(result["removed"], [])
            self.assertTrue(backup.exists())
            self.assertTrue(manifest.is_symlink())
            self.assertTrue(outside.exists())


    def test_retention_preserves_legacy_files_and_final_verified_backup(self):
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            directory = root / "backups"
            db = root / "private" / "knowledge.sqlite3"
            with KnowledgeStore(db):
                pass
            older_verified = directory / "older-verified.sqlite3"
            newer_verified = directory / "newer-verified.sqlite3"
            backup_database(db, older_verified)
            os.utime(older_verified, (older_verified.stat().st_atime, older_verified.stat().st_mtime - 60))
            backup_database(db, newer_verified)
            legacy = directory / "newer-legacy.sqlite3"
            with sqlite3.connect(legacy) as connection:
                connection.execute("CREATE TABLE probe (value TEXT)")
            os.utime(legacy, (legacy.stat().st_atime, legacy.stat().st_mtime + 60))
            plan = plan_retention(directory, keep_last=1)
            self.assertIn(str(newer_verified), plan["keep"])
            self.assertIn(str(older_verified), plan["delete"])
            self.assertNotIn(str(legacy), plan["delete"])
            self.assertIn(str(legacy), plan["legacy"])


    def test_apply_retention_requires_active_database_path(self):
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            directory = root / "backups"
            directory.mkdir()
            first = directory / "first.sqlite3"
            second = directory / "second.sqlite3"
            for path in (first, second):
                with sqlite3.connect(path) as connection:
                    connection.execute("CREATE TABLE probe (value TEXT)")
            with self.assertRaisesRegex(ValueError, "active_database is required"):
                apply_retention(directory, keep_last=1)
            self.assertTrue(first.exists())
            self.assertTrue(second.exists())


if __name__ == "__main__":
    unittest.main()
