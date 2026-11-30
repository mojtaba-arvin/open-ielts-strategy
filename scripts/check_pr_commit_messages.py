#!/usr/bin/env python3
"""Validate a PR title and every commit subject using public GitHub API pagination."""
from __future__ import annotations
import json
import os
import sys
import urllib.request
from pathlib import Path
from typing import Any, Callable
from check_commit_message import CommitMessageError, validate_message

PER_PAGE = 100
MAX_PAGES = 1000

def fetch_commit_page(repository: str, pull_number: int, page: int) -> list[dict[str, Any]]:
    url = f"https://api.github.com/repos/{repository}/pulls/{pull_number}/commits?per_page={PER_PAGE}&page={page}"
    token = os.environ.get("GH_TOKEN") or os.environ.get("GITHUB_TOKEN")
    if not token:
        raise RuntimeError("GH_TOKEN or GITHUB_TOKEN is required for authenticated GitHub API pagination")
    request = urllib.request.Request(url, headers={
        "Accept": "application/vnd.github+json",
        "Authorization": f"Bearer {token}",
        "User-Agent": "open-ielts-strategy-commit-message-audit",
        "X-GitHub-Api-Version": "2022-11-28",
    })
    with urllib.request.urlopen(request, timeout=20) as response:
        payload = json.loads(response.read().decode("utf-8"))
    if not isinstance(payload, list):
        raise RuntimeError(f"GitHub API page {page} did not return a commit list")
    return payload

def collect_commits(fetch_page: Callable[[int], list[dict[str, Any]]]) -> list[dict[str, Any]]:
    commits = []
    seen = set()
    for page in range(1, MAX_PAGES + 1):
        payload = fetch_page(page)
        if not isinstance(payload, list) or len(payload) > PER_PAGE:
            raise RuntimeError(f"malformed GitHub commit page {page}")
        if not payload:
            if page == 1:
                raise RuntimeError("GitHub returned no commits for the pull request")
            return commits
        for item in payload:
            if not isinstance(item, dict):
                raise RuntimeError(f"malformed commit entry on page {page}")
            sha, commit = item.get("sha"), item.get("commit")
            message = commit.get("message") if isinstance(commit, dict) else None
            if not isinstance(sha, str) or not sha or sha in seen:
                raise RuntimeError(f"missing or duplicate commit SHA on page {page}")
            if not isinstance(message, str) or not message.strip():
                raise RuntimeError(f"missing commit message for {sha}")
            parents = item.get("parents")
            if not isinstance(parents, list) or any(
                not isinstance(parent, dict)
                or not isinstance(parent.get("sha"), str)
                or not parent["sha"]
                for parent in parents
            ):
                raise RuntimeError(f"missing or malformed parent metadata for {sha}")
            seen.add(sha)
            commits.append(item)
        if len(payload) < PER_PAGE:
            return commits
    raise RuntimeError("commit pagination exceeded the safety limit")

def audit_pull_request(title: str, fetch_page: Callable[[int], list[dict[str, Any]]]) -> list[str]:
    errors = []
    try:
        validate_message(title, allow_pr_suffix=False)
    except CommitMessageError as exc:
        errors.append(f"PR title rejected: {exc}")
    commits = collect_commits(fetch_page)
    for index, item in enumerate(commits, start=1):
        sha, message = item["sha"], item["commit"]["message"]
        # Merge commits are integration metadata, not contributor-authored subjects.
        # Use Git parent metadata rather than trusting a message prefix.
        if len(item["parents"]) > 1:
            continue
        subject = message.splitlines()[0]
        try:
            validate_message(message)
        except CommitMessageError as exc:
            errors.append(f"commit {index} {sha[:12]} ({subject!r}) rejected: {exc}")
    return errors

def main() -> int:
    event_path, repository = os.environ.get("GITHUB_EVENT_PATH"), os.environ.get("GITHUB_REPOSITORY")
    if not event_path or not repository:
        print("missing GITHUB_EVENT_PATH or GITHUB_REPOSITORY", file=sys.stderr)
        return 1
    try:
        event = json.loads(Path(event_path).read_text(encoding="utf-8"))
        pull = event["pull_request"]
        number, title = pull["number"], pull["title"]
        if not isinstance(number, int) or not isinstance(title, str):
            raise RuntimeError("malformed pull_request number/title in event payload")
        errors = audit_pull_request(title, lambda page: fetch_commit_page(repository, number, page))
    except Exception as exc:
        print(f"commit-message validation failed closed: {exc}", file=sys.stderr)
        return 1
    if errors:
        for error in errors:
            print(error, file=sys.stderr)
        print(f"rejected: {len(errors)} commit-message violation(s)", file=sys.stderr)
        return 1
    print(f"accepted: PR title and all commits for #{number} satisfy policy")
    return 0

if __name__ == "__main__":
    raise SystemExit(main())
