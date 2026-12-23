# NotebookLM Learning Edition

**Status: Edition v0.9.0 is published with nine Packs, including IELTS Vocabulary Development v0.1.0. All nine Packs are available in immutable GitHub Releases and the public Pages catalog. Manual NotebookLM compatibility acceptance remains unverified pending the real-account test tracked by Issue #743.**

This product is designed to make original, MIT-licensed project-authored IELTS learning material easy to use in Google NotebookLM. The baseline workflow uses public GitHub Pages and immutable GitHub Release downloads; Drive and official NotebookLM API integrations are optional.

## Published Packs and release history

The Edition v0.9.0 currently publishes nine independently versioned Packs:
- **IELTS Writing Task 2 Foundations v0.1.1** — eight original Markdown lessons covering the core essay workflow.
- **IELTS Writing Task 1 v0.1.0** — seven original Markdown lessons covering Academic visual reports and General Training letters.
- **IELTS Writing Task 2 Advanced v0.1.0** — seven original Markdown lessons on position consistency, argument development, counterarguments, paragraph progression, language precision, and revision.
- **IELTS Speaking Transcript Practice v0.1.0** — seven original text-only lessons for learner-authored transcript review. It does not process audio or assess pronunciation, accent, timing, pace, intonation, or delivery.
- **IELTS Reading Strategy v0.1.0** — eight original lessons with synthetic passages and questions for evidence-first Reading practice.
- **IELTS Listening Strategy v0.1.0** — eight original text-only strategy lessons with synthetic written scripts. It cannot play, hear, transcribe, or verify audio.
- **IELTS Pronunciation Practice v0.1.0** — seven original text-only lessons on phoneme contrasts, word stress, sentence stress, connected speech, intonation, and self-monitoring. It does not assess audio.

The IELTS Vocabulary Development Pack v0.1.0 adds context-sensitive vocabulary learning, collocations, register, word families, paraphrase, retrieval, spaced review, and transfer. Download it from the [Vocabulary Development v0.1.0 Release](https://github.com/mojtaba-arvin/open-ielts-strategy/releases/tag/notebooklm-vocabulary-development-v0.1.0). The complete [Edition v0.9.0](https://github.com/mojtaba-arvin/open-ielts-strategy/releases/tag/notebooklm-v0.9.0) includes all nine Packs. The earlier Writing Task 2 Foundations v0.1.0 and Edition v0.1.0 releases carried an incorrect CC BY 4.0 metadata declaration and are superseded. Use the corrected [Writing Task 2 Foundations v0.1.1](https://github.com/mojtaba-arvin/open-ielts-strategy/releases/tag/notebooklm-writing-task-2-foundations-v0.1.1), [Writing Task 1 v0.1.0](https://github.com/mojtaba-arvin/open-ielts-strategy/releases/tag/notebooklm-writing-task-1-v0.1.0), [Writing Task 2 Advanced v0.1.0](https://github.com/mojtaba-arvin/open-ielts-strategy/releases/tag/notebooklm-writing-task-2-advanced-v0.1.0), [Speaking v0.1.0](https://github.com/mojtaba-arvin/open-ielts-strategy/releases/tag/notebooklm-speaking-v0.1.0), [Reading v0.1.0](https://github.com/mojtaba-arvin/open-ielts-strategy/releases/tag/notebooklm-reading-strategy-v0.1.0), [Listening v0.1.0](https://github.com/mojtaba-arvin/open-ielts-strategy/releases/tag/notebooklm-listening-strategy-v0.1.0), [Pronunciation v0.1.0](https://github.com/mojtaba-arvin/open-ielts-strategy/releases/tag/notebooklm-pronunciation-practice-v0.1.0), and [Edition v0.7.0](https://github.com/mojtaba-arvin/open-ielts-strategy/releases/tag/notebooklm-v0.7.0). Follow the [learner guide](learner-guide.md) to import the Markdown sources. Compatibility remains `not_tested` until a real NotebookLM acceptance run is recorded.

## Product contract

- [Product contract](product-contract.md)
- [Glossary](glossary.md)

## Release and optional adapters

- [Release engineering](release-engineering.md)
- [Personal and enterprise API capability matrix](api-capability-matrix.md)
- [Official API adapter setup and safety guide](official-api-adapter.md)
- [Optional Google Drive sync architecture](drive-sync-architecture.md)

## Start here
- [Learner guide: use the Pack inside NotebookLM](learner-guide.md) — step-by-step import, Chat, citations, practice, quizzes, flashcards, and Studio.
- [Product and technical architecture](architecture.md)
- [ADR-002: architecture decision](../architecture/adr-002-notebooklm-learning-edition.md)
- [Issue #591: product contract](https://github.com/mojtaba-arvin/open-ielts-strategy/issues/591)
- [Issue #592: NotebookLM source and learning standards](https://github.com/mojtaba-arvin/open-ielts-strategy/issues/592)
- [Issue #594: rights and publication gates](https://github.com/mojtaba-arvin/open-ielts-strategy/issues/594)

## Authoring and learning standards

- [NotebookLM learning methods](learning-methods.md)
- [Source authoring standard](source-authoring-standard.md)
- [Reusable prompt library](prompt-library.md)
- [Publisher contract](publisher-contract.md)
- [Publication rights contract](publication-rights.md)
- [Authoring templates](../../notebooklm/templates/README.md)
- [Manual NotebookLM acceptance protocol](acceptance-test-protocol.md)

## Pack portfolio
- **Published:** [IELTS Vocabulary Development v0.1.0](https://github.com/mojtaba-arvin/open-ielts-strategy/releases/tag/notebooklm-vocabulary-development-v0.1.0). Seven original lessons on meaning in context, collocation, register, word families, paraphrase, retrieval, and transfer.
- **Published:** [IELTS Writing Task 2 Foundations v0.1.1](https://github.com/mojtaba-arvin/open-ielts-strategy/releases/tag/notebooklm-writing-task-2-foundations-v0.1.1).
- **Published:** [IELTS Writing Task 1 v0.1.0](https://github.com/mojtaba-arvin/open-ielts-strategy/releases/tag/notebooklm-writing-task-1-v0.1.0).
- **Published:** [IELTS Writing Task 2 Advanced v0.1.0](https://github.com/mojtaba-arvin/open-ielts-strategy/releases/tag/notebooklm-writing-task-2-advanced-v0.1.0).
- **Published:** [IELTS Speaking Transcript Practice v0.1.0](https://github.com/mojtaba-arvin/open-ielts-strategy/releases/tag/notebooklm-speaking-v0.1.0). Text-only; no audio or delivery assessment.
- **Published:** [IELTS Reading Strategy v0.1.0](https://github.com/mojtaba-arvin/open-ielts-strategy/releases/tag/notebooklm-reading-strategy-v0.1.0). Original synthetic passages and questions only.
- **Published:** [IELTS Listening Strategy v0.1.0](https://github.com/mojtaba-arvin/open-ielts-strategy/releases/tag/notebooklm-listening-strategy-v0.1.0). Text-only; no audio playback or listening assessment.
- **Published:** [IELTS Pronunciation Practice v0.1.0](https://github.com/mojtaba-arvin/open-ielts-strategy/releases/tag/notebooklm-pronunciation-practice-v0.1.0). Written explanations and synthetic practice prompts only; no audio assessment.
- **Published:** [IELTS Study Planning v0.1.0](https://github.com/mojtaba-arvin/open-ielts-strategy/releases/tag/notebooklm-study-planning-v0.1.0). Seven original sources for learner-provided goals, realistic availability, phased plans, bounded sessions, milestones, review, and recovery. No personal learner plans are included.
- **Prepared in Issue #741:** IELTS Vocabulary Development v0.1.0, with seven original sources for contextual meaning, collocation, register, word-family form, paraphrase fidelity, retrieval, and transfer.
- **In progress:** Vocabulary has an independent Skill-and-Pack deliverable in Issue #741. Pack availability must be shown from actual Releases, not inferred from Issue or directory presence.

## Content license and publication
The original project-authored Pack sources in this Edition are licensed under the repository-wide MIT license. The Speaking Pack contains only original instructional material and synthetic examples; it does not include private learner transcripts, personal data, third-party transcripts, official IELTS questions/answers, or paid-preparation text. The Reading Pack uses original synthetic passages and questions only. The Listening Pack uses synthetic written scripts only; it contains no audio files or private transcripts. The Pronunciation Pack uses original written explanations and synthetic prompts only; it does not include private recordings or third-party audio. The Study Planning Pack uses synthetic learner profiles and schedules only; no personal study plans or learner data are included. Private or third-party source material remains excluded unless independently licensed and explicitly approved for the intended publication.

## Current availability
- Public downloadable Packs: Writing Task 2 Foundations v0.1.1, Writing Task 1 v0.1.0, Writing Task 2 Advanced v0.1.0, Speaking Transcript Practice v0.1.0, Reading Strategy v0.1.0, Listening Strategy v0.1.0, and Pronunciation Practice v0.1.0 are published. Study Planning v0.1.0 is prepared in the Issue #740 branch and is not yet a published Release.
- Edition: [NotebookLM Learning Edition v0.7.0](https://github.com/mojtaba-arvin/open-ielts-strategy/releases/tag/notebooklm-v0.7.0) is published with seven Packs.
- GitHub Pages catalog: the latest verified build completed successfully and discovered/listed seven Packs.
- Drive sync: implemented as an optional Google Drive v3 adapter; live user-authorized OAuth and NotebookLM refresh acceptance remain pending in [Issue #597](https://github.com/mojtaba-arvin/open-ielts-strategy/issues/597).
- Official Gemini Notebook API adapter: implemented as an optional personal-account integration; OAuth and explicit user authorization are required. No live user credentials are stored or tested in CI.
