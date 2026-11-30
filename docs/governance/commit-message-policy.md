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
- Summary is required, starts with lowercase letter/digit, and is lowercase except acronyms AI, API, CI, CLI, DOCX, HTTP, IELTS, ID, JSON, MCP, MP3, PDF, PR, SDK, SQL, UI, URL, WAL, WAV, YAML.
- Maximum subject length is 100 characters, including generated suffix.
- No leading/trailing whitespace or trailing period.
- GitHub-generated squash suffix " (#123)" is allowed on commit subjects only, never PR titles.
- A breaking marker and exactly one non-empty BREAKING CHANGE: ... footer must appear together. The footer follows a blank line.
- Descriptiveness and genuinely imperative wording remain editorial review, not regex claims.

## Pull requests and merge methods

The repository allows merge, squash, and rebase. PR titles are validated because squash merging can use the title as the final commit subject. Every commit subject is validated regardless of merge method. GitHub-generated merge-commit subjects (for example "Merge pull request #123 ...") are integration metadata outside this contributor-subject validator. Commit identity and attribution are governed separately.

## Local validation

Install the native hook with: python scripts/install_commit_msg_hook.py
Validate a message file with: python scripts/check_commit_message.py .git/COMMIT_EDITMSG

The hook is advisory, bypassable with --no-verify, and must be installed in each clone.

## CI and enforcement boundary

The Commit message workflow uses pull_request_target to read the validator from the exact trusted base SHA. It checks PR title and every commit using paginated, unauthenticated GitHub API reads; it does not check out or execute PR code. API failures, malformed responses, missing commits, and invalid messages fail closed.

The commit-message-gate job aggregates the validator job. This is CI validation, not required-at-merge enforcement unless the protected-branch ruleset explicitly requires commit-message-gate. Protect main currently requires validate only. The ruleset must be updated by an administrator to additionally require commit-message-gate; until then merge enforcement is UNVERIFIED. CI does not prevent arbitrary branch/ref creation.

## Historical rollout

Existing public history is not rewritten. Legacy subjects remain historical findings; new commits and PR titles must comply.
