# Deterministic NotebookLM Pack Publisher Contract

- Issue: #593.
- Status: initial implementation contract.
- Canonical policy: [Publication rights](publication-rights.md).

## Input layout

The publisher consumes a checked-out repository and one Pack definition. Edition and Pack metadata must include human-reviewed release notes; the release workflow never invents change summaries.

- notebooklm/edition.json registers the Edition ID, SemVer, and Pack IDs.
- notebooklm/packs/<pack-id>/pack.json defines Pack identity, version, locale, source inventory, and source budgets.
- notebooklm/packs/<pack-id>/metadata/<source>.json defines stable source identity, content path, MIT license, and exact publication scope.
- notebooklm/packs/<pack-id>/sources/<source>.md contains the actual UTF-8 Markdown source.

Metadata is intentionally separate from learner-facing source text. Private permission evidence is not stored in Git; metadata contains only a safe license evidence reference and provenance facts.

## Publication preconditions

For every source, the publisher requires:
- canonical stable source ID and unique source path;
- Markdown under the Pack sources directory;
- non-empty valid UTF-8 content;
- content digest equal to the exact source bytes and scope digest;
- rights status approved and explicit scope for Edition, Pack, exact content digest, Markdown/ZIP formats, worldwide territory, public audience, permitted operations, and validity period;
- for original content, or `derived` content whose complete `derived_from` list resolves through `project:<repo-relative-path>` references, the repository-wide MIT license (`MIT`, `project-license:MIT`) and the applicable redistribution operations; no manual rights, educational, privacy, or publication approval record is required;
- for third-party, user-supplied, public-domain, or derived content, applicable independent license evidence for third-party or user-supplied material;
- no detected private-key or common credential pattern;
- source and total Pack budgets not exceeded: defaults are 40 sources, 100,000 total words, 10 MiB per source, and 50 MiB total; hard per-source ceilings are 500,000 words and 200 MiB.

Unknown or pending state blocks the build. No override flag is provided.

## Output contract

The publisher rejects unmanifested files, symlinks, duplicate metadata paths, duplicate source IDs, and unresolved related-source IDs. The metadata and source directories must exactly match the declared inventory.

The publisher writes a versioned directory and deterministic ZIP containing:
- selected Markdown sources;
- canonical manifest.json;
- checksums.sha256 covering manifest and source files.

Manifest records Edition/Pack SemVer, source commit, publisher version, stable source IDs, per-source SHA-256, byte and word counts, locale, origin, license, and safe license status/reference.

The ZIP uses sorted paths, fixed timestamps, fixed file permissions, and stable compression settings. Existing output directories and ZIPs are never overwritten.

## Determinism boundary

Given identical source bytes, metadata, source commit, and publisher version, the manifest, checksum list, and ZIP must be byte-identical. Build wall-clock timestamps are intentionally excluded from the canonical manifest; workflow run time is recorded in release provenance outside the Pack content.

## Limitations

The initial publisher supports Markdown sources only. It does not create PDFs, call NotebookLM, upload to Drive, call Google APIs, scrape URLs, invoke an LLM, or claim educational correctness. Credential scanning is heuristic and is not a security or legal guarantee. JSON Schema definitions are meta-validated, actual Edition/Pack/source records are validated in CI, and CI runs the same fail-closed Pack build gate. Edition and catalog-entry manifests are validated against their schemas in tests.
