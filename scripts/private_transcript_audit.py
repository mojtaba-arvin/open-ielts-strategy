#!/usr/bin/env python3
"""Private, metadata-only intake audit for an automatic transcript.

The transcript is read from PRIVATE_TRANSCRIPT_1517 in memory and is never
written to disk or included in output. This is not an educational assessment.
"""
from __future__ import annotations

import json
import os
import sys


SECRET_NAME = "PRIVATE_TRANSCRIPT_1517"
MAX_TRANSCRIPT_CHARS = 1_000_000


def audit_transcript(value: str) -> dict[str, object]:
    if not value.strip() or len(value) > MAX_TRANSCRIPT_CHARS:
        raise ValueError("invalid input")
    lines = value.splitlines()
    words = value.split()
    paragraphs = [part for part in value.split("\n\n") if part.strip()]
    return {
        "schema_version": 1,
        "source_type": "automatic_transcript",
        "transcript_present": True,
        "character_count": len(value),
        "word_count": len(words),
        "line_count": len(lines),
        "paragraph_count": len(paragraphs),
        "asr_accuracy": "unverified",
        "educational_assessment": "not_performed",
    }


def main() -> int:
    value = os.environ.get(SECRET_NAME, "")
    if not value.strip():
        print("Private transcript is unavailable; configure the repository secret.", file=sys.stderr)
        return 2
    try:
        result = audit_transcript(value)
    except Exception:
        # Never include exception details: they may contain source text.
        print("Private transcript audit failed.", file=sys.stderr)
        return 1
    print(json.dumps(result, sort_keys=True))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
