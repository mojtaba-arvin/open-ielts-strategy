"""Import a connected-agent strategy JSON into the private local authoring workspace."""
from __future__ import annotations

import argparse
import json
import sqlite3
import sys
from pathlib import Path

from .knowledge_store import DEFAULT_DB_PATH, KnowledgeStore
from .strategy_drafts import import_agent_strategy_draft


def build_parser():
    parser = argparse.ArgumentParser(
        prog="ielts knowledge-import-draft",
        description=__doc__,
    )
    parser.add_argument("--db", default=DEFAULT_DB_PATH)
    parser.add_argument("--source-id", required=True,
                        help="Local source whose reviewed semantic items ground this draft")
    parser.add_argument("--strategy-json", required=True,
                        help="Path to the connected agent's JSON strategy content handoff")
    parser.add_argument("--strategy-id", required=True)
    parser.add_argument("--skill", required=True,
                        choices=("speaking", "writing", "reading", "listening", "general"))
    parser.add_argument("--version", default="0.1.0")
    parser.add_argument("--source-item-id", action="append", required=True,
                        help="Reviewed local semantic item ID; repeat to select multiple evidence items")
    parser.add_argument("--provider-label", default="external-agent")
    parser.add_argument("--model-label", default="unspecified")
    parser.add_argument("--output-dir", default=".local/strategy-drafts")
    return parser


def main(argv=None):
    args = build_parser().parse_args(argv)
    try:
        path = Path(args.strategy_json).expanduser().resolve(strict=True)
        if not path.is_file() or path.stat().st_size > 256_000:
            raise ValueError("agent strategy handoff must be a regular JSON file no larger than 256 KB")
        repository_root = Path(__file__).resolve().parents[1]
        private_local = repository_root / ".local"
        if path.is_relative_to(repository_root) and not path.is_relative_to(private_local):
            raise ValueError("handoff files inside the repository must be stored under the private .local/ directory")
        content = json.loads(path.read_text(encoding="utf-8"))
        with KnowledgeStore(args.db) as store:
            result = import_agent_strategy_draft(
                store, args.source_id, content,
                strategy_id=args.strategy_id, skill=args.skill, version=args.version,
                provider_name=args.provider_label, model_name=args.model_label,
                semantic_item_ids=args.source_item_id, output_dir=args.output_dir,
            )
        print(json.dumps(result, ensure_ascii=False, indent=2))
    except (OSError, UnicodeError, json.JSONDecodeError, RuntimeError,
            ValueError, KeyError, sqlite3.Error) as exc:
        print(f"ERROR: {exc}", file=sys.stderr)
        return 2
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
