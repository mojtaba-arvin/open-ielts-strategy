#!/usr/bin/env python3
"""Run the trusted-base PR commit-message validator after CI, without checking out PR code."""
from __future__ import annotations

import json
import os
import re
import sys
import urllib.error
import urllib.request
from datetime import datetime, timezone
from pathlib import Path
from typing import Any

SCRIPT_DIR = Path(__file__).resolve().parent
if str(SCRIPT_DIR) not in sys.path:
    sys.path.insert(0, str(SCRIPT_DIR))

from check_pr_commit_messages import audit_pull_request, fetch_commit_page  # noqa: E402

API_ROOT = "https://api.github.com"


def api_request(repository: str, token: str, endpoint: str, *, method: str = "GET", payload: dict[str, Any] | None = None) -> Any:
    body = None if payload is None else json.dumps(payload).encode("utf-8")
    request = urllib.request.Request(
        f"{API_ROOT}/repos/{repository}/{endpoint.lstrip('/')}",
        data=body,
        method=method,
        headers={
            "Accept": "application/vnd.github+json",
            "Authorization": f"Bearer {token}",
            "User-Agent": "open-ielts-strategy-trusted-commit-message",
            "X-GitHub-Api-Version": "2022-11-28",
            **({"Content-Type": "application/json"} if body is not None else {}),
        },
    )
    try:
        with urllib.request.urlopen(request, timeout=30) as response:
            result = json.loads(response.read().decode("utf-8"))
    except urllib.error.HTTPError as exc:
        detail = exc.read().decode("utf-8", errors="replace")
        raise RuntimeError(f"GitHub API {method} {endpoint} failed ({exc.code}): {detail[:1000]}") from exc
    return result


def select_pull_request_head(event: dict[str, Any]) -> str:
    workflow_run = event.get("workflow_run")
    if not isinstance(workflow_run, dict):
        raise RuntimeError("workflow_run event payload is missing workflow_run")
    if workflow_run.get("event") != "pull_request":
        return ""
    head_sha = workflow_run.get("head_sha")
    if not isinstance(head_sha, str) or not re.fullmatch(r"[0-9a-f]{40}", head_sha):
        raise RuntimeError("workflow_run event has no valid PR head SHA")
    return head_sha


def validate_pr_metadata(pull: dict[str, Any]) -> tuple[int, str, str, str]:
    if not isinstance(pull, dict):
        raise RuntimeError("PR association entry is not an object")
    number, state = pull.get("number"), pull.get("state")
    head, base = pull.get("head"), pull.get("base")
    if not isinstance(number, int) or isinstance(number, bool) or number <= 0:
        raise RuntimeError("PR association has a missing or malformed number")
    if not isinstance(state, str) or state not in {"open", "closed"}:
        raise RuntimeError(f"PR #{number} has a missing or malformed state")
    if not isinstance(head, dict) or not isinstance(head.get("sha"), str) or not re.fullmatch(r"[0-9a-f]{40}", head["sha"]):
        raise RuntimeError(f"PR #{number} has missing or malformed head metadata")
    if not isinstance(base, dict) or not isinstance(base.get("ref"), str) or not base["ref"]:
        raise RuntimeError(f"PR #{number} has missing or malformed base metadata")
    return number, state, head["sha"], base["ref"]


def matching_open_prs(pulls: list[dict[str, Any]], expected_head_sha: str, default_branch: str) -> list[dict[str, Any]]:
    matches = []
    seen_numbers: set[int] = set()
    for pull in pulls:
        number, state, head_sha, base_ref = validate_pr_metadata(pull)
        if number in seen_numbers:
            raise RuntimeError(f"duplicate PR association for #{number}")
        seen_numbers.add(number)
        if state == "open" and head_sha == expected_head_sha and base_ref == default_branch:
            matches.append(pull)
    return matches


def is_current_open_pr(pull: dict[str, Any], expected_head_sha: str, default_branch: str) -> bool:
    _, state, head_sha, base_ref = validate_pr_metadata(pull)
    return state == "open" and head_sha == expected_head_sha and base_ref == default_branch


def build_check_run_payload(
    *,
    head_sha: str,
    conclusion: str,
    title: str,
    summary: str,
    details_url: str,
    external_id: str,
    text: str = "",
) -> dict[str, Any]:
    if conclusion not in {"success", "failure"}:
        raise ValueError("check-run conclusion must be success or failure")
    now = datetime.now(timezone.utc).isoformat(timespec="seconds").replace("+00:00", "Z")
    output: dict[str, str] = {"title": title, "summary": summary}
    if text:
        output["text"] = text[:60000]
    return {
        "name": "trusted-commit-message",
        "head_sha": head_sha,
        "status": "completed",
        "conclusion": conclusion,
        "started_at": now,
        "completed_at": now,
        "details_url": details_url,
        "external_id": external_id[:250],
        "output": output,
    }


def validate_check_run_response(result: Any, head_sha: str, expected_conclusion: str) -> dict[str, Any]:
    if (
        not isinstance(result, dict)
        or result.get("name") != "trusted-commit-message"
        or result.get("head_sha") != head_sha
        or result.get("status") != "completed"
        or result.get("conclusion") != expected_conclusion
    ):
        raise RuntimeError("GitHub check-run creation returned mismatched or malformed check metadata")
    return result


def publish_check(
    repository: str,
    token: str,
    *,
    number: int,
    head_sha: str,
    run_id: str,
    attempt: str,
    details_url: str,
    errors: list[str],
) -> dict[str, Any]:
    success = not errors
    summary = (
        f"PR #{number}: title and every non-merge commit subject passed the trusted default-branch policy."
        if success
        else f"PR #{number}: trusted commit-message validation found {len(errors)} violation(s)."
    )
    payload = build_check_run_payload(
        head_sha=head_sha,
        conclusion="success" if success else "failure",
        title="Commit messages accepted" if success else "Commit message validation failed",
        summary=summary,
        details_url=details_url,
        external_id=f"trusted-commit-message:{run_id}:{attempt}:{number}",
        text="\n".join(errors),
    )
    result = api_request(repository, token, "check-runs", method="POST", payload=payload)
    expected_conclusion = "success" if success else "failure"
    return validate_check_run_response(result, head_sha, expected_conclusion)


def main() -> int:
    event_path = os.environ.get("GITHUB_EVENT_PATH")
    repository = os.environ.get("GITHUB_REPOSITORY")
    token = os.environ.get("GH_TOKEN") or os.environ.get("GITHUB_TOKEN")
    if not event_path or not repository or not token:
        print("missing GITHUB_EVENT_PATH, GITHUB_REPOSITORY, or GitHub token", file=sys.stderr)
        return 1
    try:
        event = json.loads(Path(event_path).read_text(encoding="utf-8"))
        workflow_run = event.get("workflow_run", {})
        if workflow_run.get("event") != "pull_request":
            print("no PR validation required for this CI event")
            return 0
        expected_head_sha = select_pull_request_head(event)
        default_branch = (event.get("repository") or {}).get("default_branch")
        if not isinstance(default_branch, str) or not default_branch:
            raise RuntimeError("repository default branch is missing from workflow_run event")
        run_id = str(workflow_run.get("id", ""))
        attempt = str(workflow_run.get("run_attempt", "1"))
        details_url = str(workflow_run.get("html_url") or "")
        if not run_id or not details_url:
            raise RuntimeError("workflow_run event is missing its run ID or URL")

        associated = api_request(repository, token, f"commits/{expected_head_sha}/pulls?per_page=100")
        if not isinstance(associated, list) or any(not isinstance(pull, dict) for pull in associated):
            raise RuntimeError("commit-to-PR association API returned a malformed response")
        if not associated:
            raise RuntimeError("no PR is associated with this pull_request CI head; refusing to publish a success check")
        current_pulls = matching_open_prs(associated, expected_head_sha, default_branch)
        failed = False
        published = 0
        for associated_pull in current_pulls:
            number = associated_pull.get("number")
            if not isinstance(number, int) or number <= 0:
                raise RuntimeError("commit-to-PR association returned a malformed PR number")
            pull = api_request(repository, token, f"pulls/{number}")
            if not isinstance(pull, dict):
                raise RuntimeError(f"PR #{number} lookup returned a malformed response")
            if not is_current_open_pr(pull, expected_head_sha, default_branch):
                print(f"skip stale, closed, or non-default-base PR #{number}; no check is published for an obsolete head")
                continue
            title = pull.get("title")
            if not isinstance(title, str):
                raise RuntimeError(f"PR #{number} has no valid title")
            errors: list[str]
            try:
                errors = audit_pull_request(title, lambda page: fetch_commit_page(repository, number, page))
            except Exception as exc:
                errors = [f"trusted validator failed closed: {type(exc).__name__}: {exc}"]

            latest = api_request(repository, token, f"pulls/{number}")
            if not isinstance(latest, dict):
                raise RuntimeError(f"PR #{number} re-read returned a malformed response")
            if not is_current_open_pr(latest, expected_head_sha, default_branch) or latest.get("title") != title:
                print(f"skip PR #{number}; its head or title changed during validation")
                continue

            check = publish_check(
                repository,
                token,
                number=number,
                head_sha=expected_head_sha,
                run_id=run_id,
                attempt=attempt,
                details_url=details_url,
                errors=errors,
            )
            published += 1
            check_url = check.get("html_url", "")
            print(f"published trusted-commit-message check for PR #{number}: {check.get('conclusion')} {check_url}")
            if errors:
                failed = True

        if published == 0:
            print("no open default-base PR currently points at this exact CI head; no trusted check is required for a stale or closed run")
        return 1 if failed else 0
    except Exception as exc:
        print(f"trusted commit-message validation failed closed: {type(exc).__name__}: {exc}", file=sys.stderr)
        return 1


if __name__ == "__main__":
    raise SystemExit(main())
