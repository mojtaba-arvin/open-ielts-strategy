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
- Apply the [Speaking, Reading, and Listening validation protocol](speaking-reading-listening-validation.md) to all non-Writing learner-facing Skills.
- Refine Speaking transcript feedback without implying audio or pronunciation assessment.
- Refine Reading strategy using learner-provided content and original examples.
- Refine Listening strategy within its documented text-only limitations; do not imply audio transcription or audio assessment.
- Preserve distinct methods rather than forcing all skills into one generic feedback template.

### P3 — Validate outcomes responsibly
- Start with observable behavior: adherence to the Skill, feedback usefulness, source fidelity, and user acceptance.
- Use synthetic cases only for regression and routing checks.
- Do not claim score gains, band prediction accuracy, examiner equivalence, or educational effectiveness without independent, appropriately designed evidence.

## Delivery status (2026-12-14)

This status separates repository foundations from validation that requires real learner participation. A Skill file, passing CI, or synthetic evaluation suite is not evidence that a learner has used or benefited from it.

Repository updates: PRs [#487](https://github.com/mojtaba-arvin/open-ielts-strategy/pull/487), [#488](https://github.com/mojtaba-arvin/open-ielts-strategy/pull/488), [#489](https://github.com/mojtaba-arvin/open-ielts-strategy/pull/489), [#492](https://github.com/mojtaba-arvin/open-ielts-strategy/pull/492), and [#493](https://github.com/mojtaba-arvin/open-ielts-strategy/pull/493) are merged. PR #489 refreshed the roadmap/locked-version status and the merged commit passed CI run [#1398](https://github.com/mojtaba-arvin/open-ielts-strategy/actions/runs/49283149395), including repository metadata, release registry, package/MCP/container/Compose/Kubernetes/Knowledge Pack/Agent System validations, the 185-case Writing evaluation suite, and unit tests. PR #492 corrected the branch-lifecycle record and passed exact-head CI [#49286563539](https://github.com/mojtaba-arvin/open-ielts-strategy/actions/runs/49286563539). PR #493 completed all four blank evaluation templates and added a regression test for exact case-ID parity; its exact-head CI [#49290021123](https://github.com/mojtaba-arvin/open-ielts-strategy/actions/runs/49290021123) and merged-main CI [#49290319124](https://github.com/mojtaba-arvin/open-ielts-strategy/actions/runs/49290319124) passed. The templates now cover Writing 185, Speaking 337, Reading 85, and Listening 100 cases. Earlier PR #488 also passed all eight ARM evaluation checks. These are repository and synthetic-regression signals only; they do not complete the paired baseline/with-Skill comparison or any private learner-practice gate. Branch-lifecycle verification and GH-005 cleanup leave only protected `main`, with zero open PRs and no non-default branches.

Current locked Skill revisions:

| Skill | Locked version | Registered source IDs |
|---|---:|---:|
| Writing Feedback | 0.41.0 | 48 |
| Speaking Transcript Feedback | 1.64.0 | 105 |
| Reading Strategy | 1.8.0 | 16 |
| Listening Strategy | 0.24.0 | 26 |
| Study Planning | 0.16.0 | 21 |
| Skill Authoring | 0.2.0 | 0 |

The public curation index currently includes records through batch 91. That index is not proof of complete source coverage; the remaining inventory and unresolved review work stay open under issue #423.

| Priority | Repository evidence | Remaining acceptance gate |
|---|---|---|
| P0 — Writing | Writing Feedback v0.41.0 is locked with 48 registered source IDs; its 185-case synthetic suite, paired evaluator, complete 185-row blank result template, and validation protocol are present. PR #493 added a regression test for exact case-ID parity across all four Skill templates. Repository CI and PR #493's exact-head/merged-main CI passed. | Run the paired baseline/with-Skill comparison using the exact v0.41.0 Skill and a fixed model/settings record. The protocol requires fresh isolated runs and externally judged results for every case; repository CI validates the suite but does not generate those outputs. Complete private practice across relevant Writing task subtypes, review feedback with the learner, and retain only a non-identifying private summary. Neither paired comparison nor learner outcome is recorded. |
| P1 — Author/review/revision | The [Chat-first Skill workflow](chat-first-skill-workflow.md) and Skill Authoring v0.2.0 define proposal, user review, practice, revision, versioning, and reuse. | Exercise the complete loop with a real user iteration: review a proposed change, practice it, incorporate feedback, save an approved version, and confirm it can be reused in a later conversation. |
| P2 — Speaking, Reading, Listening | Speaking v1.64.0 (105 sources; 337 cases), Reading v1.8.0 (16 sources; 85 cases), and Listening v0.24.0 (26 sources; 100 cases) have checked-in synthetic cases and complete matching blank result templates. The shared validation protocol preserves their distinct modality and privacy boundaries. | Run paired comparisons against each Skill's exact current locked version and complete private practice for each module. Keep Speaking transcript-only claims separate from audio evidence; keep Listening within its text-only contract. |
| P3 — Outcomes | The repository distinguishes structural, synthetic, private-practice, and educational-outcome evidence; a human-review protocol defines an annotation rubric. | No outcome study is recorded as complete. Any study requires a separately reviewed design, informed consent, qualified independent raters, adequate sampling, and an analysis limited to what the design supports. |

### Execution order and dependencies

1. P0 protocol/version alignment is complete for Writing Feedback v0.41.0. Next, run the synthetic paired comparison against that exact locked revision.
2. Complete P0 private practice and the P1 author/review/revision loop using learner-provided material; keep learner records outside this public repository.
3. Run P2 paired comparisons and private practice one Skill at a time, preserving each Skill's input and modality boundaries.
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
