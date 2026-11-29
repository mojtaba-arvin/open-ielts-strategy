# Branch naming policy

Human-authored task branches must use this exact format:

```regex
^(main|(feat|fix|test|docs|refactor|perf|ci|build|chore|audit|quality)/issue-[0-9]+-[a-z0-9]+(-[a-z0-9]+)*)$
```

Allowed types are exactly `feat`, `fix`, `test`, `docs`, `refactor`, `perf`, `ci`, `build`, `chore`, `audit`, and `quality`. The only human-authored exception is exactly `main`; the repository default branch is `main`.

Examples:
- Valid: `feat/issue-123-add-audio-ingestion`
- Valid: `fix/issue-124-handle-empty-transcript`
- Valid: `docs/issue-125-update-contributor-guide`
- Invalid: `feature/add-audio`, `agent/issue-123-task`, `work/123-task`, `perf/issue-undefined-ci-cost-optimization`

## Issue and slug requirements

Create or reuse a real, relevant Issue in this repository before creating a human task branch. The numeric Issue identifier must be the target repository's actual Issue number. Use a lowercase ASCII kebab-case slug that describes the work. Do not encode agent, command, session, date, or opaque identifiers.

## Validation

Run:

```bash
python scripts/validate_branch_name.py <branch-name>
```

The validator uses a full-string match. It is the executable source of truth; tests ensure the contract is not weakened accidentally.

## CI enforcement boundary

The `validate` job in `.github/workflows/ci.yml` validates `github.head_ref` for every `pull_request` event. This is a PR-time gate after a branch already exists. It does not prevent arbitrary Git ref creation. GitHub Actions PR validation must not be described as pre-creation enforcement.

The validator accepts only the human contract, including rejecting bot-style names. If this repository later uses a GitHub-generated bot ref, any exemption must be a narrowly scoped CI-only condition for the authenticated bot identity; it must not change this validator or its regex.

## Legacy transition inventory (2026-11-29)

Existing refs and open PR heads were preserved; no branch was renamed or deleted.

| Branch | Evidence / PR | Disposition |
|---|---|---|
| `main` | Default/base branch | Canonical default; retained |
| `chore/issue-165-commit-identity-policy` | Open PR #166, head `a8a3e7ce9dd037e20be05fea7c58a5bb76da9a68` | Compliant; preserve active PR |
| `docs/issue-109-external-acceptance-evidence` | Open PR #167, head `f2e6385bb85ea45965b317d392609abf7b9372d0` | Compliant; preserve active PR |
| `perf/issue-undefined-ci-cost-optimization` | Branch inventory; no open PR found | Legacy nonconforming ref; preserve, do not rename/delete automatically |
| `chore/issue-172-branch-naming-policy` | This implementation PR branch | Compliant; linked to Issue #172 |

The branch inventory returned these four pre-existing refs (including `main`); the two open PR heads are compliant. The `perf/issue-undefined-ci-cost-optimization` ref is a legacy nonconforming name and remains an explicit outstanding cleanup/migration item. Its branch SHA/protection state was not exposed by the available branch-search result, so no reachability or deletion-safety claim is made. Historical refs are not permission to create new nonconforming branches.

## Policy ownership

This document and `scripts/validate_branch_name.py` are the canonical policy sources. Change them together, update tests and CI, and preserve the exact allowed-prefix set. Existing PRs and historical refs are not rewritten as part of routine policy updates.
