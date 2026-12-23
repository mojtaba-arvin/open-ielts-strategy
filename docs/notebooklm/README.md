# NotebookLM Learning Edition

**Status: Edition v0.9.0 is published with nine versioned Packs in the public Pages catalog. The repository-level immutable-release setting is enabled, confirmed by Gateway read-only reconciliation [#13828](https://github.com/mojtaba-arvin/github-agent-gateway/issues/13828) and run [#51385824576](https://github.com/mojtaba-arvin/github-agent-gateway/actions/runs/51385824576) (`enabled: true`, `enforced_by_owner: false`). All 20 Releases published before that setting was enabled still report `immutable: false`; verify `immutable: true` on every new Release. Live NotebookLM compatibility remains unverified until the real-account acceptance in [Issue #743](https://github.com/mojtaba-arvin/open-ielts-strategy/issues/743) is completed.**

This product makes original, project-authored IELTS learning material available to Google NotebookLM. The baseline delivery path is the public GitHub Pages catalog backed by versioned GitHub Releases. Historical releases remain mutable at the GitHub layer. Repository-level immutable-release enforcement is enabled for future publication; verify the `immutable` field after each new Release is published. ZIP downloads remain available for offline use. Google Drive sync and the official NotebookLM API adapter are optional integrations and are not required for the baseline Edition.

## Published Edition and Pack releases

The current [NotebookLM Learning Edition v0.9.0](https://github.com/mojtaba-arvin/open-ielts-strategy/releases/tag/notebooklm-v0.9.0) contains nine independently versioned Packs:

| Pack | Published version | Contents |
|---|---|---|
| [IELTS Writing Task 2 Foundations](https://github.com/mojtaba-arvin/open-ielts-strategy/releases/tag/notebooklm-writing-task-2-foundations-v0.1.1) | v0.1.1 | Eight original Markdown lessons covering the core essay workflow. |
| [IELTS Writing Task 1](https://github.com/mojtaba-arvin/open-ielts-strategy/releases/tag/notebooklm-writing-task-1-v0.1.0) | v0.1.0 | Seven original lessons covering Academic visual reports and General Training letters. |
| [IELTS Writing Task 2 Advanced](https://github.com/mojtaba-arvin/open-ielts-strategy/releases/tag/notebooklm-writing-task-2-advanced-v0.1.0) | v0.1.0 | Seven original lessons on position consistency, argument development, counterarguments, paragraph progression, language precision, and revision. |
| [IELTS Speaking Transcript Practice](https://github.com/mojtaba-arvin/open-ielts-strategy/releases/tag/notebooklm-speaking-v0.1.0) | v0.1.0 | Seven text-only lessons for learner-authored transcript review. It does not process audio or assess pronunciation, accent, timing, pace, intonation, or delivery. |
| [IELTS Reading Strategy](https://github.com/mojtaba-arvin/open-ielts-strategy/releases/tag/notebooklm-reading-strategy-v0.1.0) | v0.1.0 | Eight original lessons with synthetic passages and questions for evidence-first Reading practice. |
| [IELTS Listening Strategy](https://github.com/mojtaba-arvin/open-ielts-strategy/releases/tag/notebooklm-listening-v0.1.0) | v0.1.0 | Eight text-only strategy lessons with synthetic written scripts. It cannot play, hear, transcribe, or verify audio. |
| [IELTS Pronunciation Practice](https://github.com/mojtaba-arvin/open-ielts-strategy/releases/tag/notebooklm-pronunciation-practice-v0.1.0) | v0.1.0 | Seven text-only lessons on phoneme contrasts, word stress, sentence stress, connected speech, intonation, and self-monitoring. It does not assess audio. |
| [IELTS Study Planning](https://github.com/mojtaba-arvin/open-ielts-strategy/releases/tag/notebooklm-study-planning-v0.1.0) | v0.1.0 | Seven original sources for learner-provided goals, realistic availability, phased plans, bounded sessions, milestones, review, and recovery. No personal learner plans are included. |
| [IELTS Vocabulary Development](https://github.com/mojtaba-arvin/open-ielts-strategy/releases/tag/notebooklm-vocabulary-development-v0.1.0) | v0.1.0 | Seven original lessons on contextual meaning, collocation, register, word families, paraphrase fidelity, retrieval, and transfer. |

The earlier Writing Task 2 Foundations v0.1.0 and Edition v0.1.0 releases carried an incorrect CC BY 4.0 metadata declaration and are superseded. Use Writing Task 2 Foundations v0.1.1 and Edition v0.9.0; do not treat superseded tags as current Pack sources.

## Direct Website import

The recommended path is one-step Website import from the public [NotebookLM Learning Edition catalog](https://mojtaba-arvin.github.io/open-ielts-strategy/). Its versioned import pages provide **Copy all Pack URLs** for the Edition and **Copy source URL** for an individual Pack; paste the copied URLs into NotebookLM using **Add sources → Website**. See the [learner guide](learner-guide.md) for the complete walkthrough. ZIP downloads remain available as an optional offline path.

## Start here

- [Set goal setup guide](set-goal.md) — copy a ready-to-use IELTS coaching instruction into NotebookLM's Set goal field.

- [Learner guide](learner-guide.md) — import a Pack, configure Chat, use citations, practise, and explore available NotebookLM features.
- [Product contract](product-contract.md)
- [Product and technical architecture](architecture.md)
- [ADR-002: architecture decision](../architecture/adr-002-notebooklm-learning-edition.md)
- [Glossary](glossary.md)
- [Release engineering](release-engineering.md)
- [NotebookLM learning methods](learning-methods.md)
- [Source authoring standard](source-authoring-standard.md)
- [Reusable prompt library](prompt-library.md)
- [Publisher contract](publisher-contract.md)
- [Publication rights contract](publication-rights.md)
- [Manual NotebookLM acceptance protocol](acceptance-test-protocol.md)
- [Personal and enterprise API capability matrix](api-capability-matrix.md)
- [Official API adapter setup and safety guide](official-api-adapter.md)
- [Optional Google Drive sync architecture](drive-sync-architecture.md)
- [Authoring templates](../../notebooklm/templates/README.md)

## Content license and publication boundaries

Original project-authored Pack sources in this Edition are licensed under the repository-wide MIT license. Third-party materials are not covered by that grant. Private or third-party source material remains excluded unless independently licensed and explicitly approved for the intended publication.

The Speaking Pack contains original instructional material and synthetic examples only; it does not include private learner transcripts, personal data, third-party transcripts, official IELTS questions/answers, or paid-preparation text. Speaking guidance is transcript-only and does not claim audio or delivery assessment. The Reading Pack uses original synthetic passages and questions only. The Listening Pack uses synthetic written scripts only and contains no audio files or private transcripts. The Pronunciation Pack uses original written explanations and synthetic prompts only; it does not include private recordings or third-party audio. The Study Planning Pack uses synthetic learner profiles and schedules only; no personal study plans or learner data are included.

Preserve source provenance and the explicit rights, privacy, and educational-review gates. A public URL, attribution, or personal-use statement is not a redistribution license. Do not publish official IELTS content, answer keys, restricted transcripts, private learner data, or material whose redistribution rights are unclear.

## Current availability and acceptance status

- **Packs and Edition:** all nine Packs listed above are published in versioned GitHub Releases, and Edition v0.9.0 is the current aggregate release. PR #781 implements the fail-closed publisher guard. The repository-level immutable-release setting is enabled, confirmed by Gateway read-only reconciliation [#13828](https://github.com/mojtaba-arvin/github-agent-gateway/issues/13828) and run [#51385824576](https://github.com/mojtaba-arvin/github-agent-gateway/actions/runs/51385824576) (`enabled: true`, `enforced_by_owner: false`). The 20 Releases published before the setting was enabled still report `immutable: false`; they remain unchanged. Independently read back every newly published Release and require `immutable: true`. The earlier mutation request [#13697](https://github.com/mojtaba-arvin/github-agent-gateway/issues/13697) returned `RESULT_UNCONFIRMED`; it was not replayed.
- **GitHub Pages:** the public catalog is deployed at [mojtaba-arvin.github.io/open-ielts-strategy](https://mojtaba-arvin.github.io/open-ielts-strategy/). Pack availability is derived from actual Releases, not draft branches or untagged working files.
- **NotebookLM compatibility:** automated repository and Pages tests do not establish live Google import, citation, Chat, Quiz, Flashcards, or Studio behavior. The real-account acceptance remains pending in [Issue #743](https://github.com/mojtaba-arvin/open-ielts-strategy/issues/743). Do not mark a Pack NotebookLM-verified until its sanitized acceptance evidence is recorded and accepted.
- **Google Drive sync:** implemented as an optional Google Drive v3 adapter using least-privilege `drive.file` OAuth, explicit user authorization, stable file IDs, and private sync state. Live user-authorized OAuth and NotebookLM source-refresh acceptance remain pending in [Issue #597](https://github.com/mojtaba-arvin/open-ielts-strategy/issues/597). Drive is not required for GitHub Release or Pages delivery.
- **Official Notebook API adapter:** implemented as an optional consumer integration. It requires user-managed OAuth and explicit authorization; no live user credentials are stored or tested in CI. It is not a dependency of the baseline Edition.

## Roadmap and governance

The complete dependency-aware delivery roadmap is tracked by [Issue #600](https://github.com/mojtaba-arvin/open-ielts-strategy/issues/600). Keep implementation evidence, content approval, live external acceptance, and optional integration gates distinct. A merged PR or passing CI proves only the software checks it actually runs; it does not prove NotebookLM account compatibility, Drive refresh behavior, learning efficacy, examiner equivalence, or IELTS score improvement.
