"""Local private Knowledge Library backup lifecycle commands."""
from __future__ import annotations

import argparse
import json
import sqlite3
import sys

from .knowledge_backup import (
    apply_retention,
    backup_database,
    inventory_backups,
    plan_retention,
    restore_database,
)


def _parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(
        prog="ielts knowledge-backup",
        description="Create, verify, inventory, restore, and conservatively prune local SQLite backups.",
    )
    commands = parser.add_subparsers(dest="action", required=True)

    create = commands.add_parser("create", help="create a SQLite backup and SHA-256 manifest")
    create.add_argument("--source", required=True)
    create.add_argument("--destination", required=True)

    restore = commands.add_parser("restore", help="verify and restore to a new destination")
    restore.add_argument("--backup", required=True)
    restore.add_argument("--destination", required=True)

    listing = commands.add_parser("list", help="inventory and verify backups in a directory")
    listing.add_argument("--directory", required=True)

    prune = commands.add_parser("prune", help="plan retention; deletion requires --apply")
    prune.add_argument("--directory", required=True)
    prune.add_argument("--keep-last", type=int, default=3)
    prune.add_argument("--active-database")
    prune.add_argument("--apply", action="store_true", help="actually delete eligible old backups")

    return parser


def main(argv=None) -> int:
    args = _parser().parse_args(argv)
    try:
        if args.action == "create":
            result = backup_database(args.source, args.destination)
        elif args.action == "restore":
            result = restore_database(args.backup, args.destination)
        elif args.action == "list":
            result = {"backups": inventory_backups(args.directory)}
        elif args.action == "prune":
            options = {
                "keep_last": args.keep_last,
                "active_database": args.active_database,
            }
            result = (
                apply_retention(args.directory, **options)
                if args.apply
                else plan_retention(args.directory, **options)
            )
        else:  # pragma: no cover - argparse enforces the command set
            raise AssertionError("unreachable command")
    except (OSError, sqlite3.Error, ValueError, RuntimeError) as exc:
        print(f"error: {exc}", file=sys.stderr)
        return 2
    print(json.dumps(result, indent=2, sort_keys=True))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
