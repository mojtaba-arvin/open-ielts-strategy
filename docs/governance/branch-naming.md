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

The `validate` job in `.github/workflows/ci.yml` validates `github.head_ref` for every human-authored `pull_request` event. The only branch-name CI exemption is the exact authenticated PR author `dependabot[bot]`; the validator itself and its regex remain unchanged and continue to reject bot-style refs. This is a PR-time gate after a branch already exists. It does not prevent arbitrary Git ref creation. GitHub Actions PR validation must not be described as pre-creation enforcement.

This narrow Dependabot exception does not bypass the separate commit-identity or trusted commit-message checks. Bot commits still require the repository's explicit automation policy and verified author/committer identity; a GitHub `web-flow` committer does not satisfy the current same-bot author/committer rule. No other bot or automation identity is exempted.

## Legacy transition inventory (2026-11-29)

Existing refs and open PR heads were preserved; no branch was renamed or deleted.

| Branch | Current SHA | Default / protected | PR reference | Disposition |
|---|---|---|---|---|
| `main` | `b9180ef91d4ffd41b4774a694a336024fc8e4c94` | default; `protected: true` | base for #166, #167, #173 | Canonical default; retain |
| `chore/issue-165-commit-identity-policy` | `a8a3e7ce9dd037e20be05fea7c58a5bb76da9a68` | `protected: false` | Open PR #166 | Canonical; preserve active PR |
| `docs/issue-109-external-acceptance-evidence` | `f2e6385bb85ea45965b317d392609abf7b9372d0` | `protected: false` | Open PR #167 | Canonical; preserve active PR |
| `perf/issue-undefined-ci-cost-optimization` | `b869511bb59e249127991cabc918632891583657` | `protected: false` | No open PR | Legacy nonconforming ref; preserve and investigate before cleanup |
| `chore/issue-172-branch-naming-policy` | `f3c81d66c667ff12bbaca41e2f3d024febf95fcb` | `protected: false` | Open PR #173 (this rollout) | Canonical; preserve until merge |

The complete GitHub branch-ref inventory at audit time contained exactly the five refs listed above. The two other open PR heads (#166 and #167) are compliant; this implementation PR (#173) is also compliant. The `perf/issue-undefined-ci-cost-optimization` ref is a legacy nonconforming name and remains an explicit outstanding migration/cleanup item. Its observed SHA is recorded above and GitHub reported `protected: false`; reachability from `main` was not established, so it must not be deleted on this evidence. Historical refs are not permission to create new nonconforming branches.

## Policy ownership

This document and `scripts/validate_branch_name.py` are the canonical policy sources. Change them together, update tests and CI, and preserve the exact allowed-prefix set. Existing PRs and historical refs are not rewritten as part of routine policy updates.
