#!/usr/bin/env python3
"""Extract private, review-required candidates from an automatic transcript."""
from __future__ import annotations

import argparse
import json
import os
import re
from pathlib import Path
import sys

ROOT = Path(__file__).resolve().parents[1]
SECRET_NAME = "PRIVATE_TRANSCRIPT_1517"
PROMPT_VERSION = "private-transcript-extract-v1"


def build_private_result(transcript: str, provider, model: str) -> dict:
    """Extract candidates in an in-memory store; never persist the raw source."""
    from open_ielts_strategy.knowledge_pipeline import extract_source, list_semantic_items
    from open_ielts_strategy.knowledge_store import KnowledgeStore

    if not isinstance(transcript, str) or not transcript.strip():
        raise ValueError("invalid input")
    with KnowledgeStore(":memory:") as store:
        imported = store.ingest_text(
            transcript,
            title="Private automatic transcript",
            source_type="podcast_transcript",
            language="en",
            rights_status="personal_copy_unverified",
        )
        extract_source(
            store,
            imported["source_id"],
            provider,
            provider_name="ollama",
            model_name=model,
            prompt_version=PROMPT_VERSION,
        )
        rows = list_semantic_items(store, imported["source_id"])
        candidates = [
            {
                "kind": row["kind"],
                "text": row["text"],
                "start_char": row["start_char"],
                "end_char": row["end_char"],
                "topic_tags": row["topic_tags"],
                "rationale": row["rationale"],
                "status": "needs_review",
            }
            for row in rows
        ]
    return {
        "schema_version": 1,
        "source_type": "automatic_transcript",
        "asr_accuracy": "unverified",
        "model_provider": "local_ollama",
        "model": model,
        "prompt_version": PROMPT_VERSION,
        "candidate_count": len(candidates),
        "claim_eligible": False,
        "publication_status": "not_approved",
        "candidates": candidates,
    }


def _write_private_output(path_value: str, payload: dict) -> Path:
    destination = Path(path_value).expanduser().resolve()
    if destination == ROOT or ROOT in destination.parents:
        raise ValueError("output must be outside the repository")
    parent_existed = destination.parent.exists()
    destination.parent.mkdir(mode=0o700, parents=True, exist_ok=True)
    if not parent_existed:
        try:
            destination.parent.chmod(0o700)
        except OSError:
            pass
    encoded = (json.dumps(payload, ensure_ascii=False, indent=2) + "\n").encode("utf-8")
    descriptor = os.open(destination, os.O_WRONLY | os.O_CREAT | os.O_EXCL, 0o600)
    try:
        with os.fdopen(descriptor, "wb") as stream:
            stream.write(encoded)
    except Exception:
        try:
            destination.unlink()
        except OSError:
            pass
        raise
    return destination


def _safe_exception_chain(exc: BaseException) -> str:
    """Return exception class names only; messages may contain private source text."""
    allowed = {
        "ExtractionError", "TimeoutError", "URLError", "HTTPError", "OSError",
        "ValueError", "RuntimeError", "JSONDecodeError", "KeyError", "TypeError",
        "MemoryError",
    }
    names = []
    current = exc
    seen = set()
    while current is not None and id(current) not in seen and len(names) < 4:
        seen.add(id(current))
        name = type(current).__name__
        safe_name = name if name in allowed else "UnexpectedError"
        if safe_name == "ExtractionError":
            code = getattr(current, "diagnostic_code", "")
            if isinstance(code, str) and re.fullmatch(r"[a-z0-9_]{1,48}", code):
                safe_name = f"ExtractionError[{code}]"
        names.append(safe_name)
        current = current.__cause__ or current.__context__
    return " -> ".join(names)


def main(argv=None, environ=None, provider_factory=None) -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--model", required=True, help="Local Ollama model name")
    parser.add_argument("--endpoint", default="http://127.0.0.1:11434/api/generate")
    parser.add_argument("--output", required=True, help="New private JSON output path outside this repository")
    args = parser.parse_args(argv)
    env = os.environ if environ is None else environ
    transcript = env.get(SECRET_NAME, "")
    if not transcript.strip():
        print("Private transcript is unavailable; set the local input environment variable.", file=sys.stderr)
        return 2
    stage = "provider_initialization"
    try:
        if provider_factory is None:
            from open_ielts_strategy.provider_registry import build_extraction_provider
            provider_factory = build_extraction_provider
        provider = provider_factory(
            "ollama", model=args.model, endpoint=args.endpoint,
        )
        stage = "model_extraction"
        result = build_private_result(transcript, provider, args.model)
        stage = "private_output_write"
        destination = _write_private_output(args.output, result)
    except Exception as exc:
        # Report only stage and exception class names. Never print messages,
        # tracebacks, prompts, model output, or source-derived text.
        diagnostic = _safe_exception_chain(exc)
        print(
            f"Private transcript extraction failed (stage={stage}; error_chain={diagnostic}). "
            "Private values and exception messages were suppressed.",
            file=sys.stderr,
        )
        return 1
    print(json.dumps({
        "status": "ok",
        "candidate_count": result["candidate_count"],
        "output_path": str(destination),
        "claim_eligible": False,
    }, sort_keys=True))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
