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
- Use [the Writing Skill validation protocol](writing-skill-validation.md) to separate structural checks, synthetic behavior comparisons, and private learner feedback.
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
- Apply the [Speaking, Reading, and Listening validation protocol](speaking-reading-listening-validation.md) to Speaking, Reading, and Listening; apply the [Pronunciation Practice validation protocol](pronunciation-practice-validation.md) to Pronunciation Practice.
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

### Current locked Skill revisions

| Skill | Locked version | Registered source IDs | Synthetic cases |
|---|---:|---:|---:|
| Writing Feedback | 0.41.12 | 66 | 204 |
| Speaking Transcript Feedback | 1.68.21 | 137 | 368 |
| Reading Strategy | 1.8.3 | 19 | 88 |
| Listening Strategy | 0.25.1 | 28 | 102 |
| Study Planning | 0.18.1 | 26 | 67 |
| Pronunciation Practice | 0.6.4 | 11 | 35 |
| Knowledge Curator | 0.8.0 | 4 | 33 |
| Skill Authoring | 0.2.0 | 0 | 16 |

Five blank result templates exactly match their corresponding Writing, Speaking, Reading, Listening, and Pronunciation case IDs in order, with no duplicate case IDs. Study Planning has a 67-case synthetic inventory but is not part of those five result-template parity checks. These are repository-level regression checks only.

The public curation index contains 56 linked records through Batch 120. The index is not proof of complete source coverage. The merged [source-review ledger](curation/source-review-ledger.json) records an inventory snapshot of 1,279 items, 844 reviewed opaque IDs, 435 unverified items, and 120 reviewed IDs currently integrated into `skills.lock`. Its policy defines a reviewed ID as one represented in an explicit batch record, progress comment, or Skill lock. This traceability ledger is not the source-processing manifest, a rights clearance, or proof that all 844 sources were substantively processed. It must not be conflated with the separate Issue #423 processing snapshot.

The latest source-processing snapshot in Issue [#423](https://github.com/mojtaba-arvin/open-ielts-strategy/issues/423) is still dated 2026-12-16: 1,279 qualifying sources; 181 processed; 65 reviewed with no new finding; 1,033 pending; 29 identity-review items; and 16 episode-number collision groups (2 resolved, 14 unresolved). These figures are not a fresh 2026-12-18 inventory. Refresh them only from authorized source material; do not infer source identity, episode order, rights, or processing status. Issue [#495](https://github.com/mojtaba-arvin/open-ielts-strategy/issues/495) remains a non-blocking public source-registry metadata task; its two generic records are not the complete curation inventory and do not block independently authored Skill changes.

| Priority | Repository evidence | Remaining acceptance gate |
|---|---|---|
| P0 — Writing | Writing Feedback v0.41.12 is locked with 66 registered source IDs, 204 unique synthetic cases, and a matching 204-row blank result template. Exact-head CI, runtime evaluation, schema checks, and case/template parity pass. | Run the paired baseline/with-Skill comparison using the exact v0.41.12 Skill and a fixed model/settings record. The protocol requires fresh isolated runs and judged results for every case; repository CI does not generate those outputs. Complete private practice across relevant Writing task subtypes, review feedback with the learner, and retain only a non-identifying private summary. Neither paired comparison nor learner outcome is recorded. |
| P1 — Author/review/revision | The [Chat-first Skill workflow](chat-first-skill-workflow.md) and Skill Authoring v0.2.0 define proposal, user review, practice, revision, versioning, and reuse. | Exercise the complete loop with a real user iteration: review a proposed change, practice it, incorporate feedback, save an approved version, and confirm it can be reused in a later conversation. |
| P2 — Speaking, Reading, Listening, Pronunciation | Speaking v1.68.21 (137 sources; 368 cases), Reading v1.8.3 (19; 88), Listening v0.25.1 (28; 102), and Pronunciation Practice v0.6.4 (11; 35) have checked-in synthetic cases and matching blank result templates. Study Planning v0.18.1 (26 sources; 67 cases) remains an additional planning module. The validation protocols preserve each Skill's distinct modality and privacy boundaries. | Run paired comparisons against each Skill's exact current locked version and complete private practice one module at a time. Keep Speaking transcript-only claims separate from audio evidence; keep Listening within its text-only contract; do not claim Pronunciation audio assessment unless audio was actually reviewed. Study Planning also needs a recorded private practice/review iteration before any usability claim. |
| P3 — Outcomes | The repository distinguishes structural, synthetic, private-practice, and educational-outcome evidence; a human-review protocol defines an annotation rubric. | No outcome study is recorded as complete. Any study requires a separately reviewed design, informed consent, qualified independent raters, adequate sampling, and an analysis limited to what the design supports. |

### Execution order and dependencies

1. Run the P0 paired comparison against the exact Writing Feedback v0.41.12 commit, then complete private Writing practice. Keep completed experiment files and learner material private.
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
