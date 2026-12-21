# ADR-002: NotebookLM Learning Edition is a separate source-first product

- Status: Proposed for review
- Date: 2026-12-21
- Related: #591–#600

## Context

The active product is the Chat-first IELTS Skill Workshop. The previous local Knowledge Pack, retrieval, CLI, MCP, and publishing implementation is retained legacy engineering and is not the default learner journey. NotebookLM is a separate Google product whose Chat and Studio experiences operate over user-selected sources. A useful integration therefore needs a publication contract and learning-oriented source design, not a second runtime or a copy of the legacy Knowledge Pack.

The repository has a strict content-rights boundary: LICENSE covers software only; LICENSE-CONTENT reserves original Skill/editorial content unless explicitly licensed; third-party sources retain their owners' rights. A public GitHub repository, citation, or URL does not grant redistribution rights.

## Decision

Establish a separate **NotebookLM Learning Edition** as a source-first publishing product. Its initial delivery path is static and credential-free:

1. Maintained source units are authored in a NotebookLM-specific content tree.
2. An offline deterministic publisher validates and builds independently versioned Packs.
3. GitHub Actions validates changes and builds release candidates.
4. An approved merge to main may publish immutable GitHub Release assets only after content, rights, QA, and release gates pass.
5. GitHub Pages provides the public catalog, instructions, compatibility information, and verified release downloads.
6. Learners import selected files into their own NotebookLM notebooks and retain control of their Google account and learning data.

NotebookLM is not a build dependency. The baseline product requires no API key, Google OAuth, local installation, Python, CLI, or account linking to download public artifacts.

## Product boundaries

### In scope
- Original, rights-approved educational source units designed for NotebookLM retrieval and citation.
- Independently versioned Packs for Writing, Speaking, Reading, Listening, Vocabulary, and Study Planning.
- Beginner onboarding, source selection, learning workflows, prompt patterns, and capability/limitation documentation.
- Markdown as canonical editable source; ZIP and Markdown bundles as baseline distribution; PDF as an optional validated rendition.
- Immutable Git tags/releases, checksums, build provenance, changelogs, and a public Pages catalog.
- Optional Drive and official NotebookLM API adapters isolated from the core publisher.

### Out of scope
- Reintroducing legacy SQLite, extraction, retrieval, local runtime, CLI, or MCP as a dependency.
- Automatically installing Skills into ChatGPT or claiming GitHub files load into ChatGPT conversations.
- Storing learner essays, transcripts, chat histories, progress, credentials, or personal data in this public repository.
- Reproducing official IELTS questions, answer keys, audio, transcripts, paid preparation content, or unlicensed third-party works.
- Claiming official IELTS scoring, examiner equivalence, score gains, or educational efficacy without appropriate independent evidence.
- Making NotebookLM API access or Google Drive connection mandatory.

## Architecture

    Approved original content
             |
             v
    NotebookLM authoring tree
             |
             v
    Schema + IDs + links + rights validation
             |
             v
    Deterministic offline Pack publisher
             |
       +-----+------+
       |            |
       v            v
    Pack files   Manifest + checksums
       |            |
       +-----+------+
             |
        PR review and merge
             |
             v
      GitHub Actions release
             |
       +-----+------+
       |            |
       v            v
    GitHub       GitHub Pages
    Releases     catalog/onboarding
       |
       +-----------------------------+
       |                             |
       v                             v
    Manual import to NotebookLM   Optional Drive/API
       |
       v
    Chat, citations, Notes, and user-triggered Studio

### Component responsibilities

| Component | Responsibility | Must not do |
|---|---|---|
| Authoring tree | Human-maintained educational source units and metadata | Store private learner data or restricted source copies |
| Rights registry | Record allowed operation and publication authorization | Treat a URL, citation, or hash as permission |
| Validator | Enforce schemas, IDs, references, rights status, privacy and budgets | Make legal or educational judgments |
| Publisher | Deterministically render Markdown/ZIP and optional PDF | Scrape arbitrary web content or call generative models |
| Manifest | Record exact versions, hashes, source IDs, toolchain and base commit | Expose private provenance or imply correctness |
| Actions | Run checks and create releases under least privilege | Bypass human rights approval or push directly to protected main |
| Pages | Present onboarding, catalog, versions and verified downloads | Present mutable main files as immutable releases |
| Drive adapter | Optional user-authorized sync to stable Drive documents | Be required for basic download or upload learner data |
| NotebookLM API adapter | Optional officially supported notebook/source operations | Promise unavailable operations or accumulate duplicate sources |

## Source and learning contract

Each source is a bounded, independently useful learning unit with a stable ID and clear title. The full source standard is tracked in #592. The expected instructional pattern includes learning objectives, prerequisites, focused explanation, rationale, original worked examples and counterexamples, misconceptions, progressive practice, answer explanations, retrieval/revision prompts, citations, provenance, and limitations.

Sources must be understandable when retrieved individually. Avoid giant all-course files, duplicate versions in one Pack, hidden assumptions, unsupported scoring claims, and undeclared cross-source dependencies. Notebook boundaries follow meaningful learner tasks and the account's source budget. Each Pack is independently usable; a combined bundle is optional.

Studio outputs are user-triggered artifacts, not canonical course sources. They may contain inaccuracies and do not automatically regenerate when sources change. A release may recommend regeneration but cannot claim the artifacts in a user's notebook were updated.

## Versioning and compatibility

Use independent SemVer for the Edition and each Pack:
- Patch: typo, clarification, metadata correction, or non-semantic repair.
- Minor: backward-compatible new learning unit, exercise, or material improvement.
- Major: incompatible source schema, stable-ID semantics, pack layout, or consumer contract.

Tags use consistent lowercase names such as notebooklm-v1.0.0 and notebooklm-writing-v1.0.0. Pack-only changes must not bump unrelated Packs. Documentation, site styling, CI-only changes, or publisher implementation changes must not automatically imply a learning-content version bump. Never move or overwrite an existing release tag.

Each release includes a manifest, SHA-256 checksums, changelog, source inventory, base commit, build/toolchain identity, rights/QA status, and compatibility metadata.

## Publication and rights gates

Publication is fail-closed. Every included unit needs explicit, applicable authorization for the intended redistribution and adaptation. Content approval, educational review, and rights/publication approval are distinct states.

The current LICENSE-CONTENT grants no redistribution license for original Skills/editorial content. Therefore, existing Skill text must not be copied or transformed into public downloadable Packs until the owner explicitly approves an applicable license/permission and the rights record is complete. A generated paraphrase is not automatically rights-cleared. Third-party material requires permission or a documented, reviewed legal basis for the exact operation.

The public repository contains only safe rights status and references; confidential permission evidence stays outside Git. Automated checks validate records but do not declare legal clearance.

## Quality and acceptance

CI validates deterministic properties: schema, required fields, stable IDs, path safety, duplicate detection, cross-references, link integrity, word/source budgets, checksums, privacy patterns, rights metadata, and reproducible output.

Human review validates educational clarity, source fidelity, examples, rights, and public claims. A manual NotebookLM acceptance run validates actual import behavior, source selection, citation grounding, prompt behavior, and representative Studio workflows. These evidence classes must remain separate. Passing CI is not proof of NotebookLM compatibility, learning gains, official band accuracy, or legal permission.

A release may claim NotebookLM-verified only when a recorded manual test identifies Pack version, test date, NotebookLM surface/account tier, source set, prompts, outcomes, and known limitations. Never include private learner material in the report.

## GitHub engineering and security

- Normal issue → branch → PR → required CI → merge workflow; no direct pushes to protected main.
- Branch names follow AGENTS.md and use the real Issue number.
- Actions permissions are least privilege; third-party Actions are pinned to immutable commit SHAs in accordance with repository policy.
- Release tags are immutable; release assets are checksum-verifiable.
- Build jobs run offline and do not execute source content.
- Baseline validation, build, Pages, and Releases do not require Google credentials.
- Drive/API credentials, if later implemented, are user-authorized, isolated, least-privilege, never committed, and never logged.
- Pages and Release downloads are public; no private learner state is published.

## Optional integrations

### Google Drive
Drive sync is optional and user-consented. Preserve stable file IDs where supported, preview updates, apply idempotently, and report partial failures. Keep credentials outside GitHub. Test actual NotebookLM refresh behavior. Studio outputs are not assumed to regenerate.

### Official NotebookLM APIs
Personal and enterprise API offerings are separate capability surfaces with different eligibility, authentication, and feature support. Re-check official documentation before implementation and release. Detect supported operations; do not simulate missing delete/replace or Drive-source features. API limitations must never block static publication.

## Alternatives considered

1. Revive legacy Knowledge Pack: rejected because it has a different runtime/authoring contract and is explicitly legacy.
2. Publish one giant PDF or Notebook: rejected because it weakens source selection, modularity, versioning, and source-budget management.
3. Require NotebookLM API or Drive OAuth: rejected because eligibility and consent would exclude users and make download unnecessarily difficult.
4. Generate all Studio artifacts in CI: rejected because Studio is interactive, can be inaccurate, and does not automatically track source changes.
5. Copy current Skills directly into Packs: rejected until a distinct publication license/permission is approved.

## Consequences

Benefits: simple public path, verifiable releases, portable source content, independently evolving Packs, and optional integrations that do not compromise basic availability.

Costs: rights and educational review add release gates; real NotebookLM compatibility requires manual acceptance; Drive/API adapters require credential, quota, lifecycle, and recovery engineering; multiple Packs require careful navigation.

## Official documentation baseline

Recheck these official documentation families during implementation because features and API availability evolve:
- NotebookLM Help Center: https://support.google.com/notebooklm/
- NotebookLM source types and limits: https://support.google.com/notebooklm/answer/16215270
- Audio Overviews: https://support.google.com/notebooklm/answer/16212820
- Video Overviews: https://support.google.com/notebooklm/answer/16212821
- Mind Maps: https://support.google.com/notebooklm/answer/16212283
- Gemini Notebook API: https://ai.google.dev/gemini-api/docs/notebooklm
- Gemini Notebook API roadmap: https://ai.google.dev/gemini-api/docs/notebooklm/roadmap

Documentation baseline reviewed: 2026-12-21. Revalidate exact pages, account-tier limits, and API feature availability before implementing claims or integrations.
