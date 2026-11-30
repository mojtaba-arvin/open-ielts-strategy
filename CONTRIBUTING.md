# Contributing

Read `AGENTS.md` and relevant policy documents before contributing. Keep additions original or synthetic unless exact rights clearance is documented. Never upload transcripts, audio/video, official test content, answer keys, or substantial source excerpts as fixtures.

## Branch naming

Create or reuse a real Issue in this repository before creating a human-authored task branch. The only permitted format is:

```text
<type>/issue-<number>-<kebab-case-slug>
```

Allowed types: `feat`, `fix`, `test`, `docs`, `refactor`, `perf`, `ci`, `build`, `chore`, `audit`, `quality`. The only exception is `main`. Validate locally:

```bash
python scripts/validate_branch_name.py feat/issue-123-example-task
```

See [the canonical branch policy](docs/governance/branch-naming.md). CI checks the PR head after branch creation; it is not a ref-creation control.

## Local checks
```bash
python scripts/validate_repo.py
python scripts/validate_branch_name.py main
python -m unittest discover -s tests -v
```

## Pull request checklist
- [ ] Scope and intended behavior documented.
- [ ] Positive, negative, and boundary routing cases included where relevant.
- [ ] Behavioral cases have explicit rubrics and original/synthetic inputs.
- [ ] Provenance and legal status recorded for sources.
- [ ] No restricted/unreviewed third-party content included.
- [ ] Skill version and lockfile updated.
- [ ] Offline checks pass.
- [ ] Documentation updated.
- [ ] No secrets or personal data included.

A passing CI run is not legal approval and does not replace the required human content/rights review, qualified educational evaluation, or explicit publication authorization. Those are domain acceptance gates, not a mandatory second-person approval for every code PR.

## Evidence-gated code PR review and merge

The implementer may review and merge their own code PR when the complete diff and risk assessment are recorded, all required checks pass on the exact head SHA, relevant offline tests pass, material review threads are resolved, and the branch is up to date and mergeable. GitHub does not allow the PR author to submit a formal approval of their own PR; self-review is recorded as self-review and must never be represented as independent peer review. Independent specialist review is risk-based, not a universal merge prerequisite. Never bypass branch protection, rulesets, required checks, or merge queues.

This code-merge policy does not change content rights, legal clearance, source permissions, human content approval, qualified educational review, learner consent, publication authorization, or production/security acceptance. Do not close those gates based on a merged PR or passing CI.


## Commit messages

Follow the canonical commit message policy at docs/governance/commit-message-policy.md for commit subjects and pull-request titles. Install the local advisory hook:

~~~bash
python scripts/install_commit_msg_hook.py
~~~

The hook can be bypassed and is not server-side enforcement. The PR commit-message job is a dependency of the required validate aggregate. A separate trusted-base pull_request_target check does not execute PR code; an administrator should require its trusted-commit-message-gate context to protect against a PR that deliberately modifies CI workflow files.
