# NotebookLM Learning Edition

**Status: Edition v0.2.0 is published with two Packs: Writing Task 2 Foundations v0.1.1 and Writing Task 1 v0.1.0. Edition v0.3.0 is being prepared with the Advanced Writing Task 2 Pack v0.1.0 in Issue #735. Manual NotebookLM compatibility acceptance remains unverified.**

This product is designed to make original, MIT-licensed project-authored IELTS learning material easy to use in Google NotebookLM. The baseline workflow uses public GitHub Pages and immutable GitHub Release downloads; Drive and official NotebookLM API integrations are optional.

## Published Packs and release history

The Edition currently publishes two independently versioned Packs:
- **IELTS Writing Task 2 Foundations v0.1.1** — eight original Markdown lessons covering the core essay workflow.
- **IELTS Writing Task 1 v0.1.0** — seven original Markdown lessons covering Academic visual reports and General Training letters.

The earlier Writing Task 2 Foundations v0.1.0 and Edition v0.1.0 releases carried an incorrect CC BY 4.0 metadata declaration and are superseded. Use the corrected [Writing Task 2 Foundations v0.1.1](https://github.com/mojtaba-arvin/open-ielts-strategy/releases/tag/notebooklm-writing-task-2-foundations-v0.1.1) and [Edition v0.2.0](https://github.com/mojtaba-arvin/open-ielts-strategy/releases/tag/notebooklm-v0.2.0). The [Writing Task 1 v0.1.0 Release](https://github.com/mojtaba-arvin/open-ielts-strategy/releases/tag/notebooklm-writing-task-1-v0.1.0) is also published. Follow the [learner guide](learner-guide.md) to import the Markdown sources. Compatibility remains `not_tested` until a real NotebookLM acceptance run is recorded.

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
- **Published:** [IELTS Writing Task 2 Foundations v0.1.1](https://github.com/mojtaba-arvin/open-ielts-strategy/releases/tag/notebooklm-writing-task-2-foundations-v0.1.1).
- **Published:** [IELTS Writing Task 1 v0.1.0](https://github.com/mojtaba-arvin/open-ielts-strategy/releases/tag/notebooklm-writing-task-1-v0.1.0).
- **Prepared in Issue #735:** IELTS Writing Task 2 Advanced v0.1.0, a reasoning-and-revision companion to Foundations. Its immutable Release will be available after the Issue-linked PR merges and the main-branch publisher verifies the assets.
- **In progress:** Speaking, Reading, Listening, Pronunciation, Study Planning, and Vocabulary each have independent Issue-backed deliverables. Pack availability must be shown from actual Releases, not inferred from Issue or directory presence.

## Content license and publication
All original project-authored Skills and learning content, plus derivatives based exclusively on verified repository files, are licensed under MIT and may be included in public NotebookLM Packs without separate legal or educational approval. Third-party, official IELTS, paid-course, and user-supplied material remains excluded unless independently licensed for the intended use.

## Current availability
- Public downloadable Packs: Writing Task 2 Foundations v0.1.1 and Writing Task 1 v0.1.0 are published. Advanced Writing Task 2 v0.1.0 is prepared in the Issue #735 branch and is not yet a published Release.
- Edition: [NotebookLM Learning Edition v0.2.0](https://github.com/mojtaba-arvin/open-ielts-strategy/releases/tag/notebooklm-v0.2.0) is published with two Packs.
- GitHub Pages catalog: deployed from immutable Release assets; the latest verified build discovered and listed two Packs.
- Drive sync: implemented as an optional Google Drive v3 adapter; live user-authorized OAuth and NotebookLM refresh acceptance remain pending in [Issue #597](https://github.com/mojtaba-arvin/open-ielts-strategy/issues/597).
- Official Gemini Notebook API adapter: implemented as an optional personal-account integration; OAuth and explicit user authorization are required. No live user credentials are stored or tested in CI.
