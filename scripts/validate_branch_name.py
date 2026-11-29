#!/usr/bin/env python3
"""Validate a human-authored Git branch name against the repository contract."""
import argparse
import re
import sys

PATTERN = re.compile(
    r"^(main|(feat|fix|test|docs|refactor|perf|ci|build|chore|audit|quality)/"
    r"issue-[0-9]+-[a-z0-9]+(-[a-z0-9]+)*)$"
)


def is_valid_branch_name(name: str) -> bool:
    """Return whether name is exactly the canonical human branch name."""
    return isinstance(name, str) and PATTERN.fullmatch(name) is not None


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("branch_name")
    args = parser.parse_args()
    if not is_valid_branch_name(args.branch_name):
        print(
            "invalid branch name; expected main or "
            "<feat|fix|test|docs|refactor|perf|ci|build|chore|audit|quality>/"
            "issue-<number>-<lowercase-kebab-case-slug>",
            file=sys.stderr,
        )
        return 1
    print(f"valid branch name: {args.branch_name}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
