# Product roadmap

## Product direction

The product is a **Chat-first IELTS Skill Workshop**. The user supplies their own or rights-cleared learning material in a ChatGPT conversation. ChatGPT helps author or revise a reusable Skill; the user reviews it, practices with it, gives feedback, and approves a version for the repository.

The repository is the durable source of truth for Skill files, behavioral cases, policy, and version history. It is not a hosted learning application, a ChatGPT Skill loader, or an automatic integration with every new conversation.

## Current user journey

1. Provide user-owned or rights-cleared material in ChatGPT.
2. Create/update a focused Skill while preserving source meaning and labeling model suggestions.
3. Review the proposed instructions and resolve assumptions.
4. Practice with a learner-authored response or original practice prompt.
5. Inspect the actual feedback and provide concrete correction.
6. Revise and re-test the Skill.
7. Save the approved Skill and a concise change note in GitHub.
8. Reuse by attaching/pasting the approved Skill into a later conversation, or by using a ChatGPT feature that explicitly supports Skills.

## Near-term priorities

### P0 — Make the first Skill genuinely useful
- Use [the Writing Skill validation protocol](evaluation/writing-skill-validation.md) to separate structural checks, synthetic behavior comparisons, and private learner feedback.
- Validate the existing Writing Feedback Skill against varied learner-authored drafts and realistic practice conversations.
- Improve feedback specificity, prioritization, explanations, and actionable next steps.
- Ensure it asks clarifying questions when task context is missing and does not invent official prompts or scoring criteria.
- Keep examples original or synthetic and protect learner privacy.

### P1 — Establish a reliable author/review/revision contract
- Keep the Skill template concise and usable in a normal conversation.
- Require explicit user review before a generated Skill becomes approved.
- Track Skill version, change rationale, known limitations, and behavioral regression cases.
- Make it easy to compare the previous and proposed Skill behavior.

### P2 — Extend to the other skills
- Apply the [Speaking, Reading, and Listening validation protocol](evaluation/speaking-reading-listening-validation.md) to Speaking, Reading, and Listening; apply the [Pronunciation Practice validation protocol](evaluation/pronunciation-practice-validation.md) to Pronunciation Practice.
- Refine Speaking transcript feedback without implying audio or pronunciation assessment.
- Refine Reading strategy using learner-provided content and original examples.
- Refine Listening strategy within its documented text-only limitations; do not imply audio transcription or audio assessment.
- Preserve distinct methods rather than forcing all skills into one generic feedback template.
- Refine Pronunciation Practice around one target feature at a time; distinguish text-based coaching from actual audio evidence and never claim an audio assessment that was not performed.

### P3 — Validate outcomes responsibly
- Start with observable behavior: adherence to the Skill, feedback usefulness, source fidelity, and user acceptance.
- Use synthetic cases only for regression and routing checks.
- Do not claim score gains, band prediction accuracy, examiner equivalence, or educational effectiveness without independent, appropriately designed evidence.

## Delivery status (2026-12-18)

This status separates repository foundations from validation that requires real learner participation. A Skill file, passing CI, or synthetic evaluation suite is not evidence that a learner has used or benefited from it.

PR [#551](https://github.com/mojtaba-arvin/open-ielts-strategy/pull/551) merged the pronunciation paraphrase repair at `4fcd9d4c6716ffd79eea2dc2a3f9940aeda0fd54`; its exact-head checks and merged-main CI run [#50252097296](https://github.com/mojtaba-arvin/open-ielts-strategy/actions/runs/50252097296) succeeded. PR [#555](https://github.com/mojtaba-arvin/open-ielts-strategy/pull/555) merged grounded Task 1 map directions at `a5eff2e29f05dfd7623cb1c3197d5760f1c1589c`; its exact-head checks and merged-main CI run [#50252578822](https://github.com/mojtaba-arvin/open-ielts-strategy/actions/runs/50252578822) succeeded. PR [#556](https://github.com/mojtaba-arvin/open-ielts-strategy/pull/556) merged the opaque source-review ledger at `405bdd6537654edf58a25756ded4cb3998a18a16`; its exact-head CI and merged-main CI run [#50252812126](https://github.com/mojtaba-arvin/open-ielts-strategy/actions/runs/50252812126) succeeded. PR [#560](https://github.com/mojtaba-arvin/open-ielts-strategy/pull/560) merged paired evaluation transition reporting at `2dd229e6283822b63d3bf12604c989c853a1fa5b`; exact-head and merged-main CI passed. The paired evaluator now reports improved, regressed, and unchanged case counts plus mean score delta by case ID, without making model or learner-outcome claims.

The closed PRs #541, #544, #552, and #553 were superseded only after their useful content was verified on main or carried into replacement PRs. PRs #551, #555, #556, and #557 are merged; their head branches were automatically deleted by GitHub. The eight remaining obsolete refs were subsequently removed through eight successful, individually guarded Gateway GH-005 requests (#8415–#8422), and every exact ref was independently read back as absent. The final complete branch inventory contains only `main` at `598bee5d016b404db48a595359fc4e3db9bae518`; the open-PR inventory is empty. Gateway GH-022 verified App installation `189590100` and the minimum GH-005 permission subset. Gateway resolved `owner-branch-lifecycle-authorization:v1` with `non_atomic_sha_preflight_acknowledged: true`; its result explicitly records `atomic_sha_guard: false` because GitHub's ref-delete endpoint does not support atomic compare-and-delete. The per-ref preflight, immediate SHA revalidation, serialized mutation, and read-after-delete evidence are retained in [closed cleanup Issue #554](https://github.com/mojtaba-arvin/open-ielts-strategy/issues/554). The machine-maintained pending-work index was refreshed successfully and now reports complete coverage, zero active Issues, and zero open PRs. This branch cleanup is complete and does not close or satisfy Issue #423's remaining product-validation work.



### Verified status refresh — 2026-12-18

- The source-review ledger now reconciles all 1,279 opaque source identifiers: 1,279 reviewed, 0 unverified, and 138 integrated into maintained Skills/evaluations. Review coverage does not mean every source produced a new finding and does not establish publication rights.
- The current `skills.lock` was read directly from `main`: Writing Feedback v0.41.20 (74 source IDs; 213 cases), Speaking Transcript Feedback v1.68.27 (143; 374), Reading Strategy v1.8.5 (21; 90), Listening Strategy v0.25.1 (28; 102), Pronunciation Practice v0.6.4 (11; 35), Study Planning v0.18.1 (26; 67), Knowledge Curator v0.8.0 (4; 33), and Skill Authoring v0.2.0 (0; 16). Skill frontmatter versions match the lockfile for all eight Skills.
- The Writing, Speaking, Reading, Listening, and Pronunciation result-template row counts currently match their case inventories (225, 408, 91, 108, and 36 respectively). This is structural parity only; result rows are not model-run evidence.
- The latest `main` CI run for `a6140581e9a47065c021e11ee2fcef29f0610e10` succeeded: [run #50280604529](https://github.com/mojtaba-arvin/open-ielts-strategy/actions/runs/50280604529).
- Remaining product validation is external to repository automation: fixed-model paired comparisons and learner-private practice/review. Do not invent model outputs, learner participation, or educational outcomes. Issue #423 remains open for those evidence gates.

### Verified status refresh — 2026-12-22

- The live default branch was inspected at `c842cad18258780aac0378e470031bee14c23a24`.
- The source-review ledger records **1,279 reviewed, 0 unverified, and 198 integrated source IDs (15.48%)**. The integrated-ID set is reconciled with `skills.lock`; one truncated opaque source ID was corrected to the exact reviewed inventory ID. Review/integration traceability is not a rights clearance or permission to redistribute source material.
- Current locked Skill versions, source counts, and synthetic case counts are listed below. All five result templates have exact ordered parity with their case inventories and remain blank: Writing 225, Speaking 411, Reading 91, Listening 108, and Pronunciation 36.
- This update contains no source text, captions, quotations, source filenames, or private paths.

### Current locked Skill revisions

| Skill | Locked version | Registered source IDs | Synthetic cases |
|---|---:|---:|---:|
| Writing Feedback | 0.41.42 | 96 | 236 |
| Speaking Transcript Feedback | 1.68.87 | 202 | 436 |
| Reading Strategy | 1.8.7 | 22 | 91 |
| Listening Strategy | 0.25.12 | 36 | 109 |
| Study Planning | 0.18.11 | 37 | 77 |
| Pronunciation Practice | 0.6.7 | 13 | 37 |
| Knowledge Curator | 0.8.0 | 4 | 33 |
| Skill Authoring | 0.2.0 | 0 | 16 |

The five blank result templates contain 236 Writing, 436 Speaking, 91 Reading, 109 Listening, and 37 Pronunciation rows respectively, matching the current synthetic case counts. Study Planning has a 77-case synthetic inventory but is not part of those five result-template checks. These are repository-level regression inputs only; they are not model-run evidence.

The public curation index is a partial navigation aid, not a processing manifest. The merged [source-review ledger](curation/source-review-ledger.json) records the complete 1,279-ID inventory: 1,279 reviewed, 0 unverified, and 201 `integrated_source_ids`. These are traceability/review measures, not rights clearance or authorization to redistribute source material. The latest Issue #423 audit records 247 private inventory records with independently authored learning output, 1,032 reviewed with no new actionable finding, 0 pending content reviews, 0 unresolved identity reviews, and all 16 episode-number collision groups resolved. Separately, the current public `skills.lock` contains 410 Skill/source memberships across 375 unique source IDs; the latest audit reports 0 unmapped public IDs, 0 destination-Skill mismatches, and 0 processed source/Skill mappings without a case-level evaluation link. These are different measures and must not be conflated: the ledger's 201 integrated IDs, the private inventory's 247 records with learning output, and the lockfile's 375 unique source IDs describe distinct sets. No private source names, paths, filenames, or text are published. Issue [#495](https://github.com/mojtaba-arvin/open-ielts-strategy/issues/495) remains a non-blocking public source-registry metadata task; its generic records are not the complete curation inventory.

| Priority | Repository evidence | Remaining acceptance gate |
|---|---|---|
| P0 — Writing | Writing Feedback v0.41.42 is locked with 96 registered source IDs and 236 synthetic cases; its blank result template contains 236 rows. | Run the paired baseline/with-Skill comparison using the exact v0.41.42 Skill text and a fixed model/settings record. Each of the 236 cases requires fresh isolated baseline and with-Skill runs plus rubric judgments; repository CI does not generate those model outputs. Complete private practice across relevant Writing task subtypes and retain only a non-identifying private summary. No paired model comparison or learner outcome is recorded. |
| P1 — Author/review/revision | The [Chat-first Skill workflow](chat-first-skill-workflow.md) and Skill Authoring v0.2.0 define proposal, user review, practice, revision, versioning, and reuse. | Exercise the complete loop with a real user iteration: review a proposed change, practice it, incorporate feedback, save an approved version, and confirm it can be reused in a later conversation. |
| P2 — Speaking, Reading, Listening, Pronunciation | Speaking v1.68.87 (202 sources; 436 cases), Reading v1.8.7 (22; 91), Listening v0.25.12 (36; 109), and Pronunciation Practice v0.6.7 (13; 37) have checked-in synthetic cases and matching blank result templates. Study Planning v0.18.11 (37 sources; 77 cases) remains an additional planning module. | Run paired comparisons against each Skill's exact current locked version and complete private practice one module at a time. Keep Speaking transcript-only claims separate from audio evidence; keep Listening within its text-only contract; do not claim Pronunciation audio assessment unless audio was actually reviewed. Study Planning also needs a recorded private practice/review iteration before any usability claim. |
| P3 — Outcomes | The repository distinguishes structural, synthetic, private-practice, and educational-outcome evidence; a human-review protocol defines an annotation rubric. | No outcome study is recorded as complete. Any study requires a separately reviewed design, informed consent, qualified independent raters, adequate sampling, and an analysis limited to what the design supports. |

### Execution order and dependencies

1. Run the P0 paired comparison against the exact Writing Feedback v0.41.42 revision, then complete private Writing practice. Keep completed experiment files and learner material private.
2. Complete the P1 author/review/revision loop with a real user iteration; repository workflow definitions do not substitute for user acceptance.
3. Run P2 paired comparisons and private practice one Skill at a time, preserving each Skill's input and modality boundaries. Include Study Planning as a distinct module rather than folding it into another Skill.
4. Consider P3 only after the earlier evidence is available and an appropriately reviewed study can be conducted.

The private-practice gates depend on voluntary learner participation and material the learner is authorized to use. Do not fabricate learner sessions, use private source repositories as substitutes for learner evidence, or mark these gates complete from repository tests.

## Explicitly out of scope for the default workflow

- Mandatory local installation, Python, CLI, SQLite, or a private knowledge database.
- Mandatory source ingestion, semantic extraction, retrieval, embeddings, or Knowledge Pack creation.
- Mandatory MCP server, Docker, Kubernetes, cloud hosting, or external provider credentials.
- Automatic loading of GitHub Skill files into ChatGPT conversations.
- Official IELTS test content, answer keys, paid course materials, or unlicensed third-party text.
- Private learner records committed to the public repository.

## Legacy implementation

The repository contains a substantial earlier Knowledge Pack and local learning-platform implementation. It is retained for now, but is not the active product direction. See [folder disposition](folder-disposition.md). No legacy subsystem should be expanded merely to make the chat-first workflow usable. Any eventual removal requires a separate dependency audit, tests, and an explicit cleanup change.

## Acceptance signals

A Skill iteration is useful only when the user can:
- Understand and approve what the Skill is intended to do.
- Supply their own material without having to operate local infrastructure.
- Run a realistic practice interaction with the Skill.
- Identify whether the resulting feedback followed the instructions.
- Request a targeted revision and see the changed behavior.
- Reuse the approved Skill in a later conversation by making it available there.

Passing repository tests alone is not user acceptance or proof of educational benefit.


## Verified status refresh — 2026-12-23

- The live default branch was inspected at `caa8f6223f3e6a9bc95aab1dc32155fab7f2ffd2`; main CI run [#51307602759](https://github.com/mojtaba-arvin/open-ielts-strategy/actions/runs/51307602759) completed successfully.
- The current `skills.lock` and each Skill's case inventory were read from that main snapshot. The table above reflects the current locked versions, registered source counts, and synthetic case counts.
- The five blank result templates currently contain 236 Writing, 436 Speaking, 91 Reading, 109 Listening, and 37 Pronunciation rows. These are offline regression inputs, not generated model outputs or learner results.
- The public source-review ledger records 1,279 reviewed IDs, 0 unverified IDs, and 201 IDs in its `integrated_source_ids` field. The latest private-inventory audit in Issue #423 separately records 247 records with independently authored learning output, 1,032 reviewed with no new actionable finding, 0 pending reviews, 0 unresolved identity reviews, and 16/16 episode-collision groups resolved.
- The current lockfile contains 410 Skill/source memberships across 375 unique source IDs. The latest provenance audit reports 0 unmapped public IDs, 0 destination-Skill mismatches, and 0 processed source/Skill mappings without a case-level evaluation link. Keep these measures distinct from the ledger's 201 integrated IDs and the private inventory's 247 records with learning output.
- The remaining gates are evidence outside repository automation: fixed-model paired baseline/with-Skill comparisons against exact current Skill revisions; voluntary private learner practice and review; and any appropriately designed educational-outcome study. CI, synthetic cases, and source-review coverage do not substitute for these observations. No model output, learner participation, or score improvement is inferred or fabricated.
- Issue [#423](https://github.com/mojtaba-arvin/open-ielts-strategy/issues/423) remains open for those remaining evidence gates. Further source review should be triggered by new inventory or a targeted quality issue, not by reprocessing the same 1,279 records.


## Current verified snapshot — 2026-12-23

This section supersedes earlier dated delivery snapshots where their status differs. It records repository evidence, not learner-outcome claims.

### Chat-first Skill Workshop

- The primary product remains the Chat-first IELTS Skill Workshop: users provide their own or rights-cleared material, review proposed Skill changes, practice, give feedback, and approve versions for GitHub reuse.
- The eight registered Skills and their current versions, source memberships, and synthetic evaluation inventories remain defined by `skills.lock` and the individual Skill packages. The latest curation reconciliation is recorded separately in Issue [#423](https://github.com/mojtaba-arvin/open-ielts-strategy/issues/423); do not conflate its private inventory, public provenance, and lockfile membership counts.
- Repository CI and synthetic cases establish structural/regression behavior only. They do not establish fixed-model lift, learner benefit, band-score gains, examiner equivalence, or educational effectiveness.

### NotebookLM distribution and published content

- The MIT-licensed NotebookLM Edition and Writing Task 2 Foundations Pack v0.1.1 are the current public releases. The earlier v0.1.0 releases are superseded because their content metadata declared the wrong license; existing tags/assets are retained and not rewritten.
- The current catalog contains nine version-pinned Pack import pages. Merged PR [#774](https://github.com/mojtaba-arvin/open-ielts-strategy/pull/774) added self-contained Website sources built from exact versioned Release ZIP assets, source-integrity checks, per-Pack URL copy, and copy-all import URLs. Main-branch Pages build and deployment succeeded in [run #51348983737](https://github.com/mojtaba-arvin/open-ielts-strategy/actions/runs/51348983737); the public catalog is [deployed here](https://mojtaba-arvin.github.io/open-ielts-strategy/).
- The nine generated pages represent Writing Task 2 Foundations, Writing Task 1, Advanced Writing Task 2, Speaking transcript practice, Reading strategy, Listening strategy, Pronunciation practice, Study planning, and Vocabulary development. Generated Pages prove release-asset packaging and deployment, not live NotebookLM import/citation/Studio compatibility.
- GitHub-level Release immutability is distinct from versioned tags, checksums, and provenance. The 20 Releases published before repository-level enforcement was enabled were independently read back on 2026-12-23 as `immutable: false`; they remain unchanged. Merged PR [#781](https://github.com/mojtaba-arvin/open-ielts-strategy/pull/781) makes the publisher fail closed if a newly published Release is not immutable and pins the exact legacy baseline. The repository-level immutable-release setting is now enabled: Gateway read-only reconciliation [#13828](https://github.com/mojtaba-arvin/github-agent-gateway/issues/13828), run [#51385824576](https://github.com/mojtaba-arvin/github-agent-gateway/actions/runs/51385824576), returned `enabled: true` and `enforced_by_owner: false`. The earlier mutation request [#13697](https://github.com/mojtaba-arvin/github-agent-gateway/issues/13697) returned `RESULT_UNCONFIRMED` and was not replayed. Read back the `immutable` field on every future Release and require `true`; enabling the setting does not retroactively change the 20 historical Releases.

### External acceptance and optional integrations

- [#743](https://github.com/mojtaba-arvin/open-ielts-strategy/issues/743) remains an owner/operator live NotebookLM compatibility check for import, source citations, Chat, Quiz/Flashcards, and Studio. It requires a real eligible Google account and must not be marked passed from CI.
- [#597](https://github.com/mojtaba-arvin/open-ielts-strategy/issues/597) tracks optional Drive sync. The adapter and mocked transport tests are implemented; only the live user-authorized `drive.file` OAuth, user-selected folder, and manual NotebookLM source-refresh acceptance remain. Drive is not required for GitHub Release/Pages delivery.
- [#423](https://github.com/mojtaba-arvin/open-ielts-strategy/issues/423) remains open for fixed-model paired baseline/with-Skill comparisons against exact locked revisions and voluntary private learner practice/review. Its inventory/provenance reconciliation and synthetic evaluation coverage are repository evidence, not substitutes for those observations. Keep private outputs and learner data outside this public repository.

### Current automation verification

- PR [#793](https://github.com/mojtaba-arvin/open-ielts-strategy/pull/793) merged the NotebookLM Set goal copy workflow at `69385efb31af3d5f82698ae42c0fc042fb7628d1`. Exact-head validation/unit tests, commit identity, trusted commit-message, and the Release-derived Pages build passed. Post-merge main CI [run #51414648280](https://github.com/mojtaba-arvin/open-ielts-strategy/actions/runs/51414648280) completed successfully, and Pages build/deployment [run #51414648325](https://github.com/mojtaba-arvin/open-ielts-strategy/actions/runs/51414648325) completed successfully.
- The latest fully verified default-branch snapshot before PR #793 remains `77b462e065c54b5588c42e9897469b70b3b6f343` (merged PR [#788](https://github.com/mojtaba-arvin/open-ielts-strategy/pull/788)). Main CI [run #51383909528](https://github.com/mojtaba-arvin/open-ielts-strategy/actions/runs/51383909528) and Release-derived NotebookLM Pages build/deployment [run #51383909675](https://github.com/mojtaba-arvin/open-ielts-strategy/actions/runs/51383909675) completed successfully.
- The trusted commit-message workflow is now required alongside the main validation check by the active `Protect main` ruleset, as recorded by merged PR [#782](https://github.com/mojtaba-arvin/open-ielts-strategy/pull/782).
- The repository-level immutable-release setting is enabled: Gateway read-only reconciliation [#13828](https://github.com/mojtaba-arvin/github-agent-gateway/issues/13828) completed successfully in run [#51385824576](https://github.com/mojtaba-arvin/github-agent-gateway/actions/runs/51385824576), and `GET /immutable-releases` returned `enabled: true` (`enforced_by_owner: false`). The 20 Releases published before that setting was enabled still report `immutable: false`; verify the `immutable` field on every newly published Release.
- Branch cleanup is governed separately by the pinned Gateway GH-005 lifecycle contract. A queued request or preview is not proof of deletion; record only terminal Gateway results and independent ref-absence read-back.


### Verified status refresh — 2026-12-24

- The latest verified `main` commit is `853d44fdee4880d677253543cbe59f3aabe6f9e5`. PR [#796](https://github.com/mojtaba-arvin/open-ielts-strategy/pull/796) corrected historical Edition release-note normalization and merged successfully. Post-merge main CI [run #51419420057](https://github.com/mojtaba-arvin/open-ielts-strategy/actions/runs/51419420057), including repository, schema, security, and unit-test validation, succeeded.
- The main-triggered NotebookLM Release verification [run #51419419922](https://github.com/mojtaba-arvin/open-ielts-strategy/actions/runs/51419419922) succeeded without publishing or modifying a Release. The Release inventory remains 20 historical Releases; all 20 were published before immutable-release enforcement and remain `immutable: false`.
- The Release-derived Pages build and deployment [run #51419977054](https://github.com/mojtaba-arvin/open-ielts-strategy/actions/runs/51419977054) succeeded on the same main commit.
- Gateway read-only reconciliation [#13828](https://github.com/mojtaba-arvin/github-agent-gateway/issues/13828), run [#51385824576](https://github.com/mojtaba-arvin/github-agent-gateway/actions/runs/51385824576), confirmed the repository-level immutable-release setting is enabled (`enabled: true`, `enforced_by_owner: false`). Independently verify `immutable: true` on every future Release; do not rewrite historical Releases.
- The remaining non-automatable gates are live NotebookLM account acceptance (#743), user-authorized Drive OAuth and NotebookLM refresh acceptance (#597), and fixed-model paired comparisons plus voluntary private learner practice (#423). These remain open and must not be inferred from repository CI.


## Engineering maintenance reconciliation — 2026-12-30

The repository's software baseline and branch lifecycle were reconciled against live GitHub state on 2026-12-30. This section supersedes earlier branch/PR counts in this document; product curriculum and pack counts above remain unchanged.

- **Bootstrap/Gateway baseline:** PR #809 merged the managed baseline and retained the manifest-owned `docs/branch-naming-policy.md` at its exact managed content/hash. The target Gateway pin is now v0.4.0 at `1adf15e1a814099b07c9430b4a83ce0162de8e26`.
- **Artifact uploads:** PR #807 merged the immutable `actions/upload-artifact` v7.0.2 commit `cf430e030ddbb5b0abf93d22962f4752f3646cd9` across the five workflows that use artifact upload. Exact-head CI, runtime-evaluation matrix, and judge-calibration checks passed; the merged-main CI also passed.
- **Dependabot branch names:** PR #811 merged a CI-only exception for the exact PR author `dependabot[bot]`. The branch-name validator and regex remain unchanged for human PRs. Commit-identity and trusted commit-message checks remain separate and strict; the exception does not admit a `web-flow` committer.
- **MCP SDK 2.x:** PR #810 and Issue #806 were closed without merge after exact-head CI installed MCP SDK 2.4.1 and failed the required FastMCP import/Streamable HTTP contract. The optional dependency remains constrained to `mcp>=1.9,<2`; a v2 migration requires a separate compatibility implementation and full transport tests.
- **Current main verification:** the merged main commit `39932071958fcd5b84305f61874bc5c2d1e6cdc0` passed the complete CI workflow after PR #811. There are no open pull requests.
- **Branch lifecycle:** the repository has `delete_branch_on_merge: true`, so GitHub automatically removed branches belonging to merged PRs. All nine remaining non-default refs were then retired through the qualified Gateway v0.4.0 GH-005 lifecycle contract. Each deletion had an exact-SHA preflight, a successful GitHub `DELETE` response, and an independent `GET` read-back returning 404. Useful work from PRs #807, #809, and #811 remains on `main`; the rejected MCP SDK 2.x-only changes and the obsolete pre-upgrade CI blob were intentionally discarded with explicit evidence. The branch inventory now contains only protected `main`; there are no open PRs.

The remaining open product evidence gates are not software implementation blockers: #423 (fixed-model comparisons and voluntary private learner practice), #597 (user-authorized Drive OAuth/publishing acceptance), and #743 (live NotebookLM compatibility acceptance). #485 remains machine-maintained pending-work state and must not be edited manually.
