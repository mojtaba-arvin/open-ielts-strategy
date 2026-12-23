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
