# NotebookLM Learning Edition

**Status: first public NotebookLM Edition and Pack releases published on 2026-12-23; manual NotebookLM compatibility acceptance is still unverified.**

This product is designed to make original, rights-approved IELTS learning material easy to use in Google NotebookLM. The baseline workflow uses public GitHub Pages and immutable GitHub Release downloads; Drive and official NotebookLM API integrations are optional.

## First published Pack

The initial Edition publishes **IELTS Writing Task 2 Foundations v0.1.0** with eight original Markdown lessons. The sources live in [the Pack source directory](../../notebooklm/packs/writing-task-2-foundations/sources/) and are published under the first-party CC BY 4.0 grant. Download the [Pack Release](https://github.com/mojtaba-arvin/open-ielts-strategy/releases/tag/notebooklm-writing-task-2-foundations-v0.1.0) or the [Edition Release](https://github.com/mojtaba-arvin/open-ielts-strategy/releases/tag/notebooklm-v0.1.0). Follow the [learner guide](learner-guide.md) to import the Markdown sources. The release metadata correctly reports compatibility as `not_tested` until a manual NotebookLM acceptance run is recorded.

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

## Planned Packs
Writing, Speaking, Reading, Listening, Vocabulary, and Study Planning will be independently versioned. Pack availability must be shown from actual Releases, not inferred from directory presence.

## Important content-rights notice
The current repository content notice reserves original Skill and editorial content. No current Skill content may be copied into a public NotebookLM Pack until an applicable redistribution/adaptation license or permission is explicitly approved. Third-party material remains subject to its owners' rights.

## Current availability
- Public downloadable Pack: not yet available.
- GitHub Pages catalog: deployed at https://mojtaba-arvin.github.io/open-ielts-strategy/; the Edition/Pack releases are published and the release workflow is refreshing the catalog.
- GitHub Releases: [Edition v0.1.0](https://github.com/mojtaba-arvin/open-ielts-strategy/releases/tag/notebooklm-v0.1.0) and [Writing Task 2 Foundations v0.1.0](https://github.com/mojtaba-arvin/open-ielts-strategy/releases/tag/notebooklm-writing-task-2-foundations-v0.1.0).
- Drive sync: implemented as an optional Google Drive v3 adapter; live user-authorized OAuth and NotebookLM refresh acceptance remain pending in [Issue #597](https://github.com/mojtaba-arvin/open-ielts-strategy/issues/597).
- Official Gemini Notebook API adapter: implemented as an optional personal-account integration; OAuth and explicit user authorization are required. No live user credentials are stored or tested in CI.
