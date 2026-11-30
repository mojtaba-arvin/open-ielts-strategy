#!/usr/bin/env python3
"""Fail the aggregate CI gate when PR commit-message validation did not pass."""
from __future__ import annotations
import os
import sys

def gate_succeeds(event_name: str, validation_result: str) -> bool:
    return event_name != "pull_request" or validation_result == "success"

def main() -> int:
    event_name = os.environ.get("EVENT_NAME", "")
    result = os.environ.get("VALIDATION_RESULT", "")
    if not gate_succeeds(event_name, result):
        print(f"commit-message validation did not succeed: {result}", file=sys.stderr)
        return 1
    print("commit-message aggregate gate passed")
    return 0

if __name__ == "__main__":
    raise SystemExit(main())
