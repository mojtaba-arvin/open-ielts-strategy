#!/usr/bin/env python3
"""Validate a commit message against the repository policy."""
from __future__ import annotations
import argparse
import re
import sys
from pathlib import Path

ALLOWED_TYPES = ("feat", "fix", "docs", "refactor", "test", "build", "ci", "chore", "perf", "revert", "style", "security")
ACRONYMS = ("AI", "API", "CI", "CLI", "DOCX", "HTTP", "HTML", "IELTS", "ID", "JSON", "MCP", "MP3", "PDF", "PR", "PRs", "SDK", "SQL", "UI", "URL", "UTC", "DB", "WAL", "WAV", "YAML", "ZIP", "NotebookLM")
_HEADER = re.compile(
    r"^(?P<type>" + "|".join(ALLOWED_TYPES) + r")"
    r"(?:\((?P<scope>[a-z0-9]+(?:-[a-z0-9]+)*)\))?"
    r"(?P<breaking>!)?: (?P<summary>[a-z0-9].*?)"
    r"(?P<suffix> \(#[1-9][0-9]*\))?$"
)
_FOOTER = re.compile(r"^BREAKING CHANGE: (\S.*)$")
_ACRONYM = re.compile(r"\b(?:" + "|".join(ACRONYMS) + r")\b")

class CommitMessageError(ValueError):
    """Raised when a message violates policy."""

def validate_message(message: str, *, allow_pr_suffix: bool = True) -> None:
    if not isinstance(message, str) or not message.strip():
        raise CommitMessageError("message is empty")
    # Git writes a final newline to the commit-msg file; ignore only that delimiter.
    message = message.rstrip("\r\n")
    if not message or message != message.strip():
        raise CommitMessageError("message has leading or trailing whitespace")
    lines = message.splitlines()
    subject = lines[0]
    if len(subject) > 100:
        raise CommitMessageError(f"subject is {len(subject)} characters; maximum is 100")
    match = _HEADER.fullmatch(subject)
    if not match:
        raise CommitMessageError("expected <type>(<optional-scope>)<optional-!>: <lowercase summary>")
    if match.group("suffix") and not allow_pr_suffix:
        raise CommitMessageError("GitHub PR-number suffix is allowed only on commit subjects")
    summary = match.group("summary")
    if re.search(r" \(#[0-9]+\)$", summary):
        raise CommitMessageError("malformed GitHub PR-number suffix")
    if summary != summary.strip() or summary.endswith("."):
        raise CommitMessageError("summary must not have surrounding whitespace or trailing period")
    plain = _ACRONYM.sub("", summary)
    if plain.lower() != plain:
        raise CommitMessageError("summary must be lowercase except approved acronyms")
    footers = [i for i, line in enumerate(lines) if line.startswith("BREAKING CHANGE:")]
    if bool(match.group("breaking")) != bool(footers):
        raise CommitMessageError("breaking ! marker and BREAKING CHANGE footer must appear together")
    if len(footers) > 1:
        raise CommitMessageError("exactly one BREAKING CHANGE footer is allowed")
    if footers:
        index = footers[0]
        if index < 2 or lines[index - 1] != "":
            raise CommitMessageError("BREAKING CHANGE footer must follow a blank line")
        if not _FOOTER.fullmatch(lines[index]):
            raise CommitMessageError("BREAKING CHANGE footer needs a non-empty explanation")

def main(argv=None) -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("message_file", type=Path)
    args = parser.parse_args(argv)
    try:
        validate_message(args.message_file.read_text(encoding="utf-8"))
    except (OSError, UnicodeError, CommitMessageError) as exc:
        print(f"commit message rejected: {exc}", file=sys.stderr)
        return 1
    print("commit message accepted")
    return 0

if __name__ == "__main__":
    raise SystemExit(main())
