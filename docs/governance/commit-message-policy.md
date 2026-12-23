# Commit message policy

This is the canonical commit-subject contract for this repository. It governs commit messages and pull-request titles; it does not replace the separate Issue-title convention in AGENTS.md.

## Header

Use: <type>(<optional-scope>)<optional-breaking-marker>: <lowercase summary>

Examples:
- feat(practice): add speaking practice workflow
- fix(retrieval): handle empty search results
- security(import): reject duplicate archive members
- test(git): cover malformed breaking-change footers
- docs(governance): clarify commit message policy
- ci(workflows): validate all pull request commit subjects
- chore(git): install the local commit message hook
- feat(api)!: remove the legacy response field

Deterministic rules:
- Allowed lowercase types: feat, fix, docs, refactor, test, build, ci, chore, perf, revert, style, security.
- Scope is optional; when present it is lowercase ASCII kebab-case.
- A breaking marker ! appears immediately before the colon.
- Summary is required, starts with lowercase letter/digit, and is lowercase except explicitly approved acronym forms (including the pluralized form `PRs`) and the exact product token `NotebookLM` (AI, API, CI, CLI, DOCX, HTML, HTTP, IELTS, ID, JSON, MCP, MP3, PDF, PR, PRs, SDK, SQL, UI, URL, UTC, DB, WAL, WAV, YAML, ZIP).
- Maximum subject length is 100 characters, including generated suffix.
- No leading/trailing whitespace or trailing period.
- GitHub-generated squash suffix " (#123)" is allowed on commit subjects only, never PR titles.
- A breaking marker and exactly one non-empty BREAKING CHANGE: ... footer must appear together. The footer follows a blank line.
- Descriptiveness and genuinely imperative wording remain editorial review, not regex claims.

## Pull requests and merge methods

The repository allows merge, squash, and rebase. PR titles are validated because squash merging can use the title as the final commit subject. Every single-parent contributor commit subject is validated regardless of merge method. A commit with more than one Git parent is treated as integration metadata and is exempt from contributor-subject validation; the checker determines this from the GitHub API parent list, never from a message prefix. Missing or malformed parent metadata fails closed. GitHub-generated merge-commit subjects (for example "Merge pull request #123 ...") are integration metadata outside this contributor-subject validator. Commit identity and attribution are governed separately.

## Local validation

Install the native hook with: python scripts/install_commit_msg_hook.py
Validate a message file with: python scripts/check_commit_message.py .git/COMMIT_EDITMSG

The hook is advisory, bypassable with --no-verify, and must be installed in each clone.

## CI and enforcement boundary

The required CI workflow runs commit-message for pull requests, propagates its result through commit-message-gate, and makes validate depend on that gate. The live main ruleset currently requires validate, so this aggregate remains the active fail-closed commit-message gate.

The independent trusted workflow listens for completion of the CI workflow through workflow_run. It checks out only the trusted default branch, fetches PR metadata and commit subjects through pull-requests:read, never checks out or executes PR code, and publishes a trusted-commit-message check run against the exact PR head using checks:write. The previous pull_request_target validator was retired because GitHub terminated it with startup_failure before job creation. The workflow_run replacement becomes active only after its definition is merged to the default branch; verify it on a subsequent PR before treating it as operational. The trusted-commit-message context is not yet required by the live main ruleset. An administrator should add that exact context after the active ruleset is read and verified through the authorized Gateway path. CI does not prevent arbitrary branch/ref creation.

## Historical rollout

Existing public history is not rewritten. Legacy subjects remain historical findings; new commits and PR titles must comply.
