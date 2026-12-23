# NotebookLM Learning Edition

**Status: Edition v0.2.0 is prepared with two Packs: Writing Task 2 Foundations v0.1.1 and Writing Task 1 v0.1.0. The Edition v0.2.0 / Writing Task 1 release and Pages refresh will be verified after merge. Manual NotebookLM compatibility acceptance remains unverified.**

This product is designed to make original, MIT-licensed project-authored IELTS learning material easy to use in Google NotebookLM. The baseline workflow uses public GitHub Pages and immutable GitHub Release downloads; Drive and official NotebookLM API integrations are optional.

## First Pack and corrected release

The first public candidate is **IELTS Writing Task 2 Foundations v0.1.1**, containing eight original Markdown lessons. The sources live in [the Pack source directory](../../notebooklm/packs/writing-task-2-foundations/sources/) and are licensed under the repository-wide MIT license. The earlier [Pack v0.1.0](https://github.com/mojtaba-arvin/open-ielts-strategy/releases/tag/notebooklm-writing-task-2-foundations-v0.1.0) and [Edition v0.1.0](https://github.com/mojtaba-arvin/open-ielts-strategy/releases/tag/notebooklm-v0.1.0) were published with an incorrect CC BY 4.0 metadata declaration and are superseded. Do not use v0.1.0; use the corrected [Pack v0.1.1](https://github.com/mojtaba-arvin/open-ielts-strategy/releases/tag/notebooklm-writing-task-2-foundations-v0.1.1) and [Edition v0.1.1](https://github.com/mojtaba-arvin/open-ielts-strategy/releases/tag/notebooklm-v0.1.1), which are now published. Follow the [learner guide](learner-guide.md) to import the Markdown sources. Compatibility remains `not_tested` until a real NotebookLM acceptance run is recorded.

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
- **Prepared in this change:** IELTS Writing Task 1 v0.1.0, covering Academic visual reports and General Training letters. Its immutable Release will be available after the Issue-linked PR merges and the main-branch publisher verifies the assets.
- **In progress:** Advanced Writing Task 2, Speaking, Reading, Listening, Pronunciation, Study Planning, and Vocabulary each have independent Issue-backed deliverables. Pack availability must be shown from actual Releases, not inferred from Issue or directory presence.

## Content license and publication
All original project-authored Skills and learning content, plus derivatives based exclusively on verified repository files, are licensed under MIT and may be included in public NotebookLM Packs without separate legal or educational approval. Third-party, official IELTS, paid-course, and user-supplied material remains excluded unless independently licensed for the intended use.

## Current availability
- Public downloadable Pack: MIT-licensed Writing Task 2 Foundations v0.1.1 is published. Writing Task 1 v0.1.0 is prepared in the current Issue #734 branch and is not yet a published Release.
- GitHub Pages catalog: deployed and refreshed successfully at https://mojtaba-arvin.github.io/open-ielts-strategy/.
- GitHub Releases: [Edition v0.1.1](https://github.com/mojtaba-arvin/open-ielts-strategy/releases/tag/notebooklm-v0.1.1) and [Writing Task 2 Foundations v0.1.1](https://github.com/mojtaba-arvin/open-ielts-strategy/releases/tag/notebooklm-writing-task-2-foundations-v0.1.1) are the current published releases. Edition v0.2.0 will include Writing Task 1 after the current PR merges and release verification completes. The earlier v0.1.0 metadata release is superseded.
- Drive sync: implemented as an optional Google Drive v3 adapter; live user-authorized OAuth and NotebookLM refresh acceptance remain pending in [Issue #597](https://github.com/mojtaba-arvin/open-ielts-strategy/issues/597).
- Official Gemini Notebook API adapter: implemented as an optional personal-account integration; OAuth and explicit user authorization are required. No live user credentials are stored or tested in CI.
