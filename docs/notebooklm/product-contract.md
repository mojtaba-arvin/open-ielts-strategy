# NotebookLM Learning Edition — Product Contract

- Product: Open IELTS Strategy — NotebookLM Learning Edition.
- Contract version: 1.
- Status: nine public Pack Releases exist. As of 2026-12-23, all 20 historical GitHub Releases reported `immutable: false`; they are versioned but mutable. The repository-level immutable-release setting is enabled (Gateway read-back: `enabled: true`); verify that each newly published Release reports `immutable: true`. All 20 historical Releases remain mutable. NotebookLM compatibility remains a separate manual acceptance state.
- Owner: Open IELTS Strategy repository maintainers.

## 1. Product promise

Provide original, well-structured MIT-licensed IELTS learning sources that a learner can import into Google NotebookLM with minimal technical effort, then use for source-grounded study, practice, retrieval, and revision.

The product supplies the learning content, source organization, onboarding, reusable prompts, integrity metadata, and versioned downloads. NotebookLM supplies the source-grounded Chat and Studio experience.

## 2. Target users and primary jobs

Primary users:
- independent IELTS learners using a personal NotebookLM account;
- tutors who want a structured, reusable source set;
- self-directed learners who prefer audio, flashcards, quizzes, and evidence-linked explanations.

Primary jobs:
- understand a specific IELTS skill or subskill;
- compare strategies and recognize when each is appropriate;
- practice a skill and diagnose the reason for errors;
- retrieve concepts from memory and revisit weak areas;
- create NotebookLM study artifacts from approved sources.

The baseline product must be usable without Git, Python, a CLI, OAuth, Google Drive, or a paid NotebookLM subscription. Actual NotebookLM quotas and feature availability remain controlled by Google and the user's account.

## 3. User journey

1. Discover the Edition through GitHub Pages.
2. Select a Pack based on a clear learning goal.
3. Review its scope, language, version, source count, license, compatibility notes, and Release history.
4. Download the version-pinned Pack ZIP or individual source files. Historical Releases remain mutable at the GitHub layer. The repository-level immutable-release setting is enabled; verify the `immutable` field on every new Release.
5. Create a NotebookLM Notebook for that learning goal.
6. Import the sources and follow the Start Here guide.
7. Use the learning map, focused source selection, grounded Chat, retrieval practice, and Studio prompts.
8. Inspect citations and verify generated outputs against original sources.
9. When a new Pack version is published, review its changelog and intentionally import the update or use the optional Drive workflow.

## 4. Product components

### Edition

The Edition defines the shared product contract, source schemas, publication policy, and aggregate Pack composition. It has its own SemVer and versioned GitHub Release. New Releases must be GitHub-immutable after repository enforcement is enabled; existing historical Releases are not retroactively immutable.

### Pack

A Pack is an independently versioned, focused learning unit (for example Writing, Speaking, Reading, Listening, Vocabulary, or Study Planning). It can be downloaded and used without the other Packs.

### Source

A Source is a self-contained Markdown learning unit with a stable source ID, educational structure, language, content digest, MIT license record, source digest, and Pack scope.

### Publisher

The Publisher validates source inventory, rights scope, content integrity, budgets, and cross-references; then creates deterministic manifests, ZIPs, and checksums.

### Public catalog

GitHub Pages is the human-friendly discovery and onboarding surface. It must show only real, verified GitHub Release assets. It must not infer that a Pack is published merely because a directory exists.

## 5. Content quality contract

Every published learning source must:
- have observable learning outcomes;
- explain one coherent concept or strategy;
- define key terms and prerequisites;
- provide a reasoned method or procedure;
- include original worked examples and useful counterexamples;
- identify common errors and their causes;
- include guided and independent retrieval practice;
- provide answer explanations with evidence;
- state limitations and source provenance.

A Pack must fit declared source-count, word-count, per-source byte, and total-byte budgets. The current Publisher defaults are conservative Edition choices and are not guarantees about Google's quotas.

## 6. NotebookLM use contract

The product teaches learners to:
- map concepts and prerequisites before studying;
- select only relevant sources for focused questions;
- request citations and inspect the cited passages;
- attempt answers before revealing explanations;
- use quizzes and flashcards for retrieval practice;
- compare strategies with evidence;
- review Audio, Video, Slides, Infographics, and other Studio outputs against the original sources.

NotebookLM outputs are generated by Google and may contain errors. The Edition does not guarantee that generated outputs are correct, complete, or automatically refreshed after a source changes.

## 7. Rights, safety, and privacy

No source is publishable merely because it exists in the repository or was used in a Skill.

For original NotebookLM Pack sources and derivatives whose complete source set resolves to repository files, the repository-wide MIT license applies. Their metadata records origin, license, exact digest, and Pack scope; no external rights confirmation, separate legal sign-off, educational approval, privacy approval, or per-source publication approval is required. The merged main-branch change is the publication decision. Automated schema, inventory, originality-oriented authoring, secret, and private-data checks remain mandatory.

For third-party, user-supplied, public-domain, or externally derived material, require source-specific permission covering the exact intended operations and scope; isolate only the affected source while that evidence is unresolved. Existing project-authored Skills and editorial content are already covered by MIT and can be adapted into Packs. Never copy official IELTS test content or paid third-party materials without permission.

Public GitHub assets must not contain learner submissions, private transcripts, chat histories, Google account identifiers, OAuth tokens, private Drive file IDs, or confidential rights evidence.

## 8. Version and compatibility contract

- Edition and Pack SemVer are independent.
- Pack tags use notebooklm-PACK_ID-vMAJOR.MINOR.PATCH.
- Edition tags use notebooklm-vMAJOR.MINOR.PATCH.
- Published tags and Release assets are versioned. Current historical Releases are mutable (`immutable: false`); after repository enforcement is enabled, new Releases must report `immutable: true`. Existing Releases are never rewritten.
- A content change under an existing Pack tag requires a Pack version bump.
- A composition change under an existing Edition tag requires an Edition version bump.
- A manual acceptance report is tied to an exact Pack version.
- CI schema validation is not proof of NotebookLM compatibility.
- Drive Sync and official API adapters are optional and cannot become dependencies of the download workflow.

## 9. Non-goals

The Edition is not:
- an official IELTS product or an IELTS endorsement;
- an exam score predictor or a substitute for an examiner;
- a replacement for NotebookLM;
- a general-purpose AI model or RAG backend;
- a repository for private learner work or progress tracking;
- a promise that every NotebookLM feature is available on every plan, account type, or mobile device;
- a mandatory Google Drive or OAuth integration.

## 10. Definition of done for a Pack release

A Pack can be labeled released only when:
- its metadata and all sources validate against the current schemas;
- source inventory is complete and has no unmanifested files;
- all source references resolve;
- rights and publication gates pass;
- budgets are within limits;
- deterministic ZIP, manifest, and checksums build successfully;
- the Pack tag does not already exist with different content;
- release notes are reviewed;
- the versioned GitHub Release and provenance are published, and GitHub reports `immutable: true` for the newly published Release.

A Pack can be labeled NotebookLM-verified only when a real manual acceptance report for that exact version passes all required test cases. Release and verification are different states.
