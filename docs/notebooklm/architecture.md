# NotebookLM Learning Edition — Product and Technical Architecture

- Status: Architecture baseline; implementation tracked by Issues #591–#600.
- Decision record: [ADR-002](../architecture/adr-002-notebooklm-learning-edition.md).
- Last reviewed: 2026-12-21.

## 1. Product promise

A learner can discover, download, import, and study from a public NotebookLM Pack without Git, CLI, Python, Google OAuth, Drive sync, or a NotebookLM API integration.

The Edition is a curated source product, not a NotebookLM clone, autonomous course generator, or new retrieval runtime. NotebookLM supplies source-grounded Chat and user-triggered Studio experiences; this repository supplies well-engineered learning sources, instructions, versioned downloads, and quality evidence.

## 2. User journeys

### Quick start
1. Open the public Pages catalog.
2. Choose a skill-focused Pack and review its version, scope, license, and source count.
3. Copy the Pack's version-pinned Website URL, or use the catalog's **Copy all Pack URLs** action.
4. Create a NotebookLM notebook, choose **Add sources → Website**, and paste the URL or newline-separated URL list.
5. Start with the Pack's START HERE guide and use its included prompts and learning workflows; verify important answers against cited passages.
6. Use the version-pinned Release ZIP only when an offline/local-file import is preferred. Historical Releases remain mutable at the GitHub layer. Repository-level immutable-release enforcement is enabled for future publication; verify the `immutable` field after each new Release is published.

### Selective study
Choose only sources relevant to a task. Keep NotebookLM source count below the user's account limit and reserve capacity for personal notes. Each Pack exposes a source inventory and recommended minimal source sets.

### Drive-backed study (optional)
A user may explicitly connect a Drive integration that updates stable Docs/Drive sources. This is not required for downloads. Explain sync timing and what does not sync, including Studio artifacts.

### API-managed study (optional)
If official NotebookLM API operations are available to the user's account, an adapter may create notebooks and upload sources. The UI shows exact available capabilities and a manual-import fallback.

## 3. Repository architecture

| Layer | Canonical location | Contract |
|---|---|---|
| Product and decisions | docs/architecture/adr-002-notebooklm-learning-edition.md, docs/notebooklm/ | Decisions, workflows, limitations, standards |
| Pack authoring | notebooklm/packs/<pack-id>/ | Original MIT-licensed source units |
| Shared templates | notebooklm/templates/ | Source, prompt, and learning-unit templates |
| Policy | notebooklm/policies/ | Rights, publication, quality and compatibility |
| Contracts | notebooklm/schemas/ | Manifest and source schemas |
| Publisher | scripts/notebooklm/ | Offline deterministic build and validation |
| CI/CD | .github/workflows/notebooklm-*.yml | Validation, release, Pages |
| Public site | `site/notebooklm/`, built by `scripts/build_notebooklm_site.py` and `scripts/build_notebooklm_import_pages.py` | Public onboarding, Release-derived catalog, and version-pinned Website import pages |
| Releases | GitHub tags and Releases | Versioned artifacts and checksums; repository-level immutable-release setting is enabled; verify each new Release reports `immutable: true` |

These are the current canonical implementation locations. The publisher, schemas, workflows, and Pages site are implemented; changes must inspect and reuse the existing validators and build conventions.

## 4. Canonical source and artifact flow

Git is the canonical source of truth for approved public Pack source. Builds are offline and deterministic. They must not scrape URLs, invoke an LLM, read a private database, access learner data, or depend on Google credentials.

A build consumes the exact source tree at a pinned Git commit, Edition/Pack metadata, schema/policy versions, explicit publication authorization for each content unit, and a pinned toolchain.

It produces normalized source files, Pack and Edition manifests, SHA-256 inventory, per-Pack and aggregate ZIPs, Markdown bundle, optional validated PDF, machine-readable validation report, and build provenance.

Build outputs are derived artifacts; publish them as versioned Release assets rather than committing generated copies unless repository conventions require otherwise. New Releases must be marked immutable by GitHub after repository enforcement is enabled.

## 5. Source contract

The full learning-source standard is owned by Issue #592. Minimum requirements:
- Stable ID independent of title.
- One clear learning task or concept per source.
- Self-contained explanation and explicit prerequisites.
- Consistent headings and descriptive filenames.
- Original/synthetic examples or explicit redistribution permission.
- Citations/provenance without exposing private identifiers.
- Known limitations and uncertainty labels.
- Explicit relationships to other source IDs.
- Rights/publication status checked before packaging.

Each Pack contains a START HERE guide, learning map, source inventory, recommended import sets, bounded lessons, practice and answer explanations, glossary, prompt library, changelog, and manifest.

## 6. Pack taxonomy

| Pack ID | Learning scope | Independence |
|---|---|---|
| writing | Writing Task 1/2 strategies, analysis, development, cohesion, language and revision | Standalone |
| speaking | Response development, fluency/coherence, transcript-based language feedback and practice | Standalone; no unsupported audio assessment |
| reading | Passage comprehension, evidence location, question types, timing and error analysis | Standalone |
| listening | Listening strategies and text-supported review | Standalone; preserve text-only modality limits |
| vocabulary | Meaning, collocation, precision, context, retrieval and review | Standalone |
| study-planning | Diagnostics, planning, prioritization and revision cadence | Standalone |

A combined Edition bundle is a convenience. It must not force a learner to load all sources into one Notebook.

## 7. NotebookLM interaction model

User guidance teaches source selection and evidence checking, not only prompt copying:
1. Map the source set and prerequisites before asking for a summary.
2. Select only relevant sources for a focused question.
3. Use a tutor/Learning Guide style for one concept at a time.
4. Ask for source-grounded explanations and inspect citations.
5. Use worked examples, counterexamples, and comparison tables.
6. Practice retrieval: answer before revealing explanations.
7. Classify mistakes and revisit the underlying concept.
8. Save only useful, reviewed Notes; distinguish personal interpretation from source facts.
9. Use Flashcards/Quizzes for recall and review.
10. Use Audio/Video Overview, Mind Maps, Study Guides, Reports, Data Tables, Slides, or Infographics for a defined learning purpose; verify outputs against original sources.

Studio outputs are user-triggered artifacts, not canonical sources. They may contain inaccuracies and do not automatically regenerate when sources change.

## 8. Versioning and manifests

Edition and Packs have separate SemVer lines. Pack versions change only when that Pack's educational source contract/content changes. Shared schema or compatibility changes may require an Edition update according to compatibility policy.

Each manifest identifies schema version, Edition/Pack IDs and versions, stable source IDs, paths, byte sizes, word counts and SHA-256, source relationships, recommended import groups, source format and locale, safe rights status/reference, educational review status, base commit, publisher/toolchain version, UTC build time, additions/modifications/removals/deprecations, compatibility and known limitations.

Checksums prove integrity relative to the manifest; they do not prove authorship, rights, correctness, or educational effectiveness.

## 9. GitHub delivery and automation

PRs are the normal route for source, policy, workflow, and site changes. Actions validate schema, metadata, source/link/reference integrity, rights/privacy, duplicates, size/source budgets, deterministic build, checksums, site links, and release preflight.

After a reviewed merge to main, Actions may publish only when all required gates pass. Release creation is idempotent and rejects an existing tag. Release permissions are least-privilege. Pages deploys from the approved production source. Preview deployments must not expose secrets or unreviewed content.

The first public release should be deliberately small: one fully reviewed and rights-cleared Pack, not six incomplete Packs.

## 10. Rights, privacy, and trust

Original project-authored Skills and editorial content, plus derivatives whose complete `derived_from` set resolves to repository files, are covered by the repository-wide MIT license and may be adapted into public Packs. Third-party and user-supplied material remains excluded unless independently licensed.

No private learner submissions, transcripts, ChatGPT conversations, personal progress, Google tokens, or confidential permission evidence belong in the public repository or release assets. Third-party source URLs do not authorize copying. Original examples should be synthetic and must not reproduce protected test materials.

The publisher validates the MIT license declaration, exact source digest, Pack scope, inventory, and deterministic outputs. It does not impose separate legal, educational, privacy, or publication sign-offs on first-party original or project-derived content. Automated secret/private-data checks remain mandatory.

## 11. Optional integration adapters

### Google Drive
Drive sync is optional and user-consented. Preserve stable file IDs where supported, preview updates, apply idempotently, and report partial failures. Keep credentials outside GitHub and avoid broad scopes. Test actual NotebookLM refresh behavior before documenting it as supported.

### Official NotebookLM API
Treat personal and enterprise API variants as distinct. Maintain a live capability matrix for eligibility, authentication, create/list/get operations, source types, quotas, deletion/replacement, and Drive support. Use only officially documented capabilities. If a capability is missing, show the limitation and fall back to manual import.

## 12. Operational and release evidence

Each release exposes tag and URL, source commit SHA, workflow run, Pack versions, manifest/checksums, provenance/attestation where supported, rights/educational review state, NotebookLM manual acceptance status/date, and known limitations.

Evidence labels remain distinct: schema-validated, rights-reviewed, education-reviewed, NotebookLM-manually-verified, and released are separate states.

## 13. Rollout and Definition of Done

### P0 — Foundation
- ADR and product contract accepted.
- Repository-wide MIT license is explicit; automated source-integrity and privacy/security checks pass.
- Source/manifest schema and deterministic publisher tested.
- One Pack passes source QA and actual NotebookLM manual acceptance.

### P1 — Public delivery
- GitHub Release workflow with versioned assets and verified GitHub immutability for new Releases.
- Pages catalog and no-install onboarding.
- Checksums, provenance, changelog and verified downloads.

### P2 — Content expansion
- Remaining Packs developed and reviewed independently.
- Prompt library and learning workflows completed.
- Per-Pack compatibility and source-budget guidance.

### P3 — Optional integrations
- Drive adapter and official API adapter only after separate security, consent, quota, and lifecycle designs pass.

The Edition has a published versioned Release and nine published Pack Releases. Release publication, GitHub Release immutability, and NotebookLM compatibility are separate states. Gateway read-only reconciliation [#13828](https://github.com/mojtaba-arvin/github-agent-gateway/issues/13828) verified that the repository-level immutable-release setting is enabled (`enabled: true`, `enforced_by_owner: false`) in run [#51385824576](https://github.com/mojtaba-arvin/github-agent-gateway/actions/runs/51385824576). The 20 Releases published before enforcement was enabled still report `immutable: false`; verify every newly published Release independently. No Pack is NotebookLM-verified until a real import/citation/Studio acceptance run is recorded in Issue #743.


## One-step Website import (2026-12-23)

The primary learner path is a direct Google NotebookLM Website import. It must not require downloading a ZIP, extracting it, or uploading multiple local files.

### Build contract

- The Pages catalog is derived from published Pack GitHub Releases, not the mutable default branch.
- The catalog retains every non-revoked stable version for each Pack and identifies the latest version for the learner-facing card. Explicitly superseded or withdrawn release tags are listed in `notebooklm/revoked-releases.json` and are never published as import sources.
- For every released Pack version, the Pages workflow downloads that exact version's ZIP asset and validates the archive manifest, Pack identity, SemVer, source count, source inventory, UTF-8 content, and every source SHA-256 digest.
- The generator publishes a versioned URL at `/import/<pack-id>/<version>/`. The HTML page embeds all approved Markdown source text directly in source-bounded sections. It does not rely on crawler traversal, linked Markdown files, or JavaScript rendering.
- Only `manifest.json`, `checksums.sha256`, and the exact manifest-listed `sources/*.md` files are accepted from the archive. Unsafe paths, symlinks, duplicate entries, unmanifested files, corrupt archives, and digest mismatches fail the Pages build.
- Older version pages remain available because the Pages build regenerates the full stable Pack version history on every deployment.
- The catalog offers per-Pack URL copy and a single action that copies all current Pack URLs newline-separated. The learner pastes the list into NotebookLM **Add sources → Website**.
- ZIP and checksum downloads remain available as an optional offline/archive route.

### Trust and compatibility boundaries

The automated build proves that each HTML page contains the exact approved Markdown source bytes from the selected Release ZIP. It does not prove that Google's crawler accepted the URL, that citations resolve as expected, or that Chat, Quiz, Flashcards, and Studio behave correctly. Those remain the explicit live NotebookLM acceptance checks in Issue #743. A later Pack version receives a new URL; an existing NotebookLM source remains a snapshot and must be replaced manually to use the new version.
