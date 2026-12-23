# Commit message audit — 2026-11-30

## Scope and method
- Repository: mojtaba-arvin/open-ielts-strategy; default branch: main.
- Main HEAD: dc46323476bb6fbbe9e6ccb045b9eac8aec7b0af.
- Reachable main history: 161 commits (100 + 61; next page empty).
- PR inventory: 166 records (100 + 66; next page empty).
- PR #166: all 48 commits enumerated; all 48 conform to the prospective policy.
- Coverage excludes unreachable refs, deleted branches, and commits no longer reachable from main.

## Existing controls
- AGENTS.md defined a Conventional Commit-style Issue-title convention, not a commit-message grammar.
- No commit-message validator, tests, local hook, template, PR-title check, or paginated all-commit PR check existed.
- Before this PR, CI had one validate job. Protect main requires validate and permits merge, squash, and rebase.
- This PR adds commit-message -> commit-message-gate -> required validate dependency for pull_request runs. It also adds a separate pull_request_target workflow that reads the exact base SHA and does not execute PR code.
- The current ruleset does not require the separate trusted-commit-message-gate context. Available GitHub tools expose ruleset reads but no ruleset mutation; this stronger trust-boundary check cannot be configured here.

## Findings under the new prospective policy
- Main commits: 161; conforming: 121; legacy violations: 40.
- PR titles: 166; conforming: 115; legacy violations: 51.
- PR #166 commits: 48/48 conforming.
- No historical commit, PR title, author, or committer was rewritten.

### Historical commit subjects (report only)
- 51163db0cac523420738dc61b80b4c0a037c1195 — Bound PDF document import decompression resources
- 2a49fd3c135e93073318ae7487df16cabb994201 — Harden published retrieval evaluator input handling
- f203d901f2ec93901e9cfa13cad26a76d9993627 — Clarify rights and review boundaries in private authoring UI (#157)
- 2c7ae3bb93d82d8e724b197889bcf5cf55c8c9ce — test(documents): normalize corrupt DOCX member CRC (#154)
- ba4648307335baa1a4ffd9fab44e3ed2a9730d97 — fix(security): validate complete loopback Host authority (#152)
- 16a744a1d3b1664d82c16593d2a964489ee73e9e — test(recovery): exercise SQLite WAL backup and restore (#147)
- 564c22f42701b96f1c462be15d2dfd1782395802 — test: accept generated strategy through portable Knowledge Pack (#136)
- 4266677765b75a7322ec502ade7a6da07b36a169 — Refresh retrieval evaluation and production roadmap (#123)
- a2485f7a25faaff8ffadcdaf4d8ee9cf87b51f8e — Add offline relevance metrics for published retrieval (#122)
- 340ec7a58c36ae3240680c905717033761758f93 — Rebase bounded DOCX extraction onto current main (#121)
- 69753a1c3f561f300346efe8401fed8205f7bfde — Cover PDF import boundary and rejection cases (#120)
- 1d1d0836905225d77d349cfc4a7ca34fe1379494 — Prevent overflow in hybrid embedding similarity scores (#119)
- 386bc2901a0eb456b5c48db2a48eec17a0041d67 — Stop PDF text extraction at the configured output limit (#118)
- 8eba1d219bf4c8a0b7eb15f565ed040c2e9d4cae — Test restore cleanup after invalid backup input (#117)
- 59c2166c3b0e9199a9f9031efa362b1d6b9feca5 — Normalize malformed and unreadable DOCX import failures (#116)
- a779fef8146ba1a9a734919e78434ff402b0a486 — Create private backup and restore files exclusively
- a60f36f4ce2fc9d9fbea925f4bb3ad352b9dbe28 — Harden private database directory creation
- a03ad0a36c3bf9fc78eb28837221d5fe862aa0b4 — Preserve existing directory permissions during backup and restore (#112)
- de31a1906666edd0cfd8bc019b6403c0f82f6f22 — Fix multi-rater Practice calibration statistics
- 1eebbcc6c6efc57e7d8fe23fea348fabf03e42a5 — Support continuing persisted Practice evaluation sessions (#108)
- f85e5b2917af9f1fb6cc16f20298da911319640b — Document Knowledge Pack authoring bootstrap and adapter status (#107)
- bb7eeb1d69c50c2aec24d52e6d6d0990a767cf0b — Add safe Knowledge Pack authoring bootstrap and adapter status (#106)
- 3a9f711cfa6d70aeb51581771e7fb09e66a313c2 — Expose Knowledge Pack authoring and release commands in unified CLI (#105)
- 7ebdeb1d8e8c21b432f18ed5030b245e1d7d6150 — Document durable learner and formative Practice workflows (#104)
- 2a4ec5c0c5396d7f7d681c1620a793e667baa822 — Add evidence-grounded learner response evaluation for Practice (#103)
- 52586ee4b40fb9c7486d647b4ae676c774b40834 — Persist learner-scoped Study progress and Mentor conversations (#102)
- 681c0db734bb65347544efde05f5896ca4d20f47 — Product integration: capability adapters and unified CLI (#101)
- d498efb686cbc38d965a77f2ec9e269114b786e3 — Mentor Mode: bounded multi-turn grounded sessions (#100)
- 713e3b6841fc227c092f5593fccb1d0e8a2817e7 — Practice: local session and attempt persistence (#98)
- 147fbf3af29b67ac4c5dafdb42be9f90195c4dff — Study Mode: prerequisite-aware learning progression (#96)
- 4e03ac5b2f4bb7541e94c620bf6f6c64abe0ea22 — Product foundation: explicit Knowledge Pack readiness gate (#95)
- 95fb68399e4ecc855e1c60c134742f010f23cba1 — feat: publish versioned Knowledge Pack and learning runtime
- ffef28770bedaed0720fe6ad32110535b4188918 — feat(evaluation): add paired Skill Lift audit reporting (#46)
- 2ef44d788a14234277c61614c9171078d2d5b5f5 — fix(writing): repair escaped Markdown line breaks (#38)
- 134ff599fdd52aa7e4f1bfe8b9fbd6002c2c5d90 — rebase external evaluation validation onto current main (#12)
- e2eb59f05a52562ac93fb1528f929e866ef916eb — feat: add original IELTS Listening strategy and runtime hardening
- a6ea6f6d17d31d125e04ef4c058a254b4c02a4ee — feat: add original IELTS Reading strategy skill
- b3018fe2da6b96c88efd345d50437d53d58ed165 — Add deterministic skill composition and dependency validation
- 13009f683d19064bca46ec4765c6a2fcee284248 — Implement evaluation-first IELTS strategy foundation
- 33cc2ceda3626dca93bf0c6d486182dfb8a83c46 — Initial commit

### Historical PR titles (report only)
- PR #159: Bound PDF document import decompression resources
- PR #158: Harden published retrieval evaluator input handling
- PR #157: Clarify rights and review boundaries in private authoring UI
- PR #156: Harden rendered Kubernetes operator profile validation
- PR #154: test(documents): normalize corrupt DOCX member CRC
- PR #152: fix(security): validate complete loopback Host authority
- PR #147: test(recovery): exercise SQLite WAL backup and restore
- PR #136: test: accept generated strategy through portable Knowledge Pack
- PR #135: test: accept generated strategy through portable Knowledge Pack
- PR #124: Cover document archive and PDF page expansion limits
- PR #123: Refresh retrieval evaluation and production roadmap
- PR #122: Add offline relevance metrics for published retrieval
- PR #121: Stream DOCX XML extraction within the output budget
- PR #120: Cover PDF import size and parser rejection boundaries
- PR #119: Prevent overflow in hybrid embedding similarity scores
- PR #118: Stop PDF text extraction at the configured output limit
- PR #117: Verify restore cleanup for invalid SQLite backups
- PR #116: Normalize malformed and unreadable DOCX import failures
- PR #115: Create private backup and restore files exclusively
- PR #114: Harden private directories for the local knowledge store
- PR #113: Keep local Practice review databases private
- PR #112: Preserve existing directory permissions during backup and restore
- PR #111: Fix multi-rater Practice calibration statistics
- PR #110: feat(knowledge): add governed Knowledge Pack publishing and published practice runtime
- PR #108: Support continuing persisted Practice evaluation sessions
- PR #107: Document Knowledge Pack authoring and adapter diagnostics
- PR #106: Add safe Knowledge Pack authoring bootstrap and adapter status
- PR #105: Complete unified CLI coverage for Knowledge Pack workflows
- PR #104: Document persistent Study, Mentor and Practice workflows
- PR #103: Add evidence-grounded learner response evaluation for Practice
- PR #102: Persist learner-scoped Study progress and Mentor conversations
- PR #101: Product integration: capability adapters and unified CLI
- PR #100: Mentor Mode: bounded multi-turn grounded sessions
- PR #99: Product integration: capability adapters and unified CLI
- PR #98: Practice: local session and attempt persistence
- PR #97: Mentor Mode: bounded multi-turn grounded sessions
- PR #96: Study Mode: prerequisite-aware learning progression
- PR #95: Product foundation: explicit Knowledge Pack readiness gate
- PR #85: docs: reconcile roadmap with merged Knowledge Pack platform
- PR #84: ci: final validation of Knowledge Pack infrastructure
- PR #82: ci: validate Knowledge Pack infrastructure additions
- PR #81: chore(ci): verify Knowledge Pack feature branch
- PR #80: feat: introduce portable versioned Knowledge Pack and learning runtime
- PR #78: feat(mcp): let ChatGPT inspect extracted private strategies
- PR #77: feat(mcp): add opt-in ChatGPT-assisted private knowledge ingestion
- PR #46: feat(evaluation): add paired Skill Lift audit reporting
- PR #38: fix(writing): repair escaped Markdown line breaks
- PR #16: feat: add original IELTS Listening strategy skill
- PR #15: feat: add original IELTS Reading strategy skill
- PR #2: Add deterministic skill composition and dependency validation
- PR #1: Implement evaluation-first IELTS skills foundation and conservative content governance

## Implemented controls
- Canonical policy: docs/governance/commit-message-policy.md.
- Validator: scripts/check_commit_message.py.
- Paginated PR validator: scripts/check_pr_commit_messages.py; validates title and every commit, fails closed on malformed responses, missing/duplicate SHAs, API errors, and pagination safety-limit exhaustion.
- Tests: tests/test_commit_message.py; includes positive/negative/boundary, breaking footer, invalid non-head commit, pagination, missing-data, and API-error cases.
- Local hook: scripts/install_commit_msg_hook.py and scripts/hooks/commit-msg; the installer refuses to overwrite an existing custom hook.
- PR workflow: .github/workflows/commit-message.yml uses pull_request_target, reads validator from exact trusted base SHA, does not execute PR code, has no secrets/write token, and checks title plus all commit subjects.
- The CI workflow's commit-message-gate propagates validation failure into validate, which Protect main already requires. The trusted-commit-message-gate check is an additional base-trusted defense and is not required today. Do not claim resistance to workflow-tampering PRs until an administrator requires that exact trusted check.
- Historical history and IELTS content/source registries remain untouched.


## Current enforcement status — 2026-12-23

This section supersedes the enforcement-status statements above where they conflict. The 2026-11-30 inventory, counts, and historical findings remain an unchanged snapshot.

- The active `Protect main` ruleset is ID `27785173`. Its two required status contexts are `validate` and `trusted-commit-message`, both from GitHub Actions integration `15368`. PR [#782](https://github.com/mojtaba-arvin/open-ielts-strategy/pull/782) records the live ruleset read-back and rollout.
- The required `trusted-commit-message` context is produced by the independent `.github/workflows/trusted-commit-message.yml` workflow. It listens for completion of the CI workflow through `workflow_run`, checks out only the trusted default-branch policy, reads PR metadata and commit subjects without checking out or executing PR code, and publishes the check against the exact PR head SHA.
- The CI workflow's internal `commit-message-gate` job propagates its result into required `validate`; it is not the separately required `trusted-commit-message` context. Do not conflate either with the older name `trusted-commit-message-gate`, which is not the configured required context.
- The earlier `pull_request_target` validator was retired after GitHub terminated it with `startup_failure`; the active `workflow_run` implementation is the enforcement path.
- Operational verification: PR [#784](https://github.com/mojtaba-arvin/open-ielts-strategy/pull/784) passed exact-head CI run [#51378864794](https://github.com/mojtaba-arvin/open-ielts-strategy/actions/runs/51378864794), and its separate trusted validator completed successfully in run [#51379670900](https://github.com/mojtaba-arvin/open-ielts-strategy/actions/runs/51379670900).
- Because the trusted validator is triggered by `workflow_run`, it may be associated with the trusted default-branch workflow SHA rather than appearing in a PR-head `pull_request` run listing. Verify the exact PR/head in the trusted workflow job before declaring the required context missing.
- Future ruleset changes must preserve both required contexts and be verified by live read-back. A successful CI run alone is insufficient if the trusted context is absent, skipped, pending, or failing.
