# NotebookLM Edition — Release Engineering

- Issue: #595.
- Status: release automation design and implementation.
- Related: ADR-002, publisher contract, publication-rights policy.

## 1. Release model

The Edition and every Pack use independent SemVer.

- Edition tag: notebooklm-vMAJOR.MINOR.PATCH
- Pack tag: notebooklm-PACK_ID-vMAJOR.MINOR.PATCH

A Pack release is a deterministic, versioned snapshot of that Pack's sources. The Edition release is a deterministic, versioned aggregate snapshot of the Pack versions listed in its Edition manifest. GitHub-level release immutability is a separate repository setting. The repository-level immutable-release setting is enabled, as confirmed by Gateway read-only reconciliation [#13828](https://github.com/mojtaba-arvin/github-agent-gateway/issues/13828) and run [#51385824576](https://github.com/mojtaba-arvin/github-agent-gateway/actions/runs/51385824576) (`enabled: true`, `enforced_by_owner: false`). The 20 Releases published before the setting was enabled reported `immutable: false`; they remain versioned but mutable and must not be described as GitHub-immutable. Every newly published Release must independently report `immutable: true`. Enabling the setting does not retroactively make historical Releases immutable.

A Pack content or metadata change requires a Pack version change. A changed Pack manifest under an existing Pack tag is rejected. A changed Pack composition under an existing Edition tag is rejected; bump the Edition version to publish a new aggregate snapshot.

The Pack manifest identifies the Edition but deliberately does not embed the Edition version. This keeps Pack versions independent from unrelated Edition releases. The Edition manifest records the exact Pack versions and hashes included in the aggregate snapshot.

## 2. Authoring requirements

Before a release candidate can be built:
- notebooklm/edition.json must register one or more Packs and include an Edition version and human-reviewed release notes.
- Every registered Pack must have pack.json with its own SemVer and human-reviewed release notes.
- Every source must pass content-digest, scope, inventory, and privacy/security checks. First-party original Pack sources use the repository-wide MIT license and do not require per-source legal, educational, privacy, or publication sign-off. Third-party, user-supplied, and derived sources retain targeted source-specific evidence and review gates.
- The source inventory must fit declared NotebookLM source budgets.
- The current schemas and publisher tests must pass.

The Edition release notes describe the aggregate snapshot. Each Pack's release notes describe that Pack's changes. Release automation never invents semantic changes or silently increments versions.

## 3. Build outputs

For each Pack:
- Pack ZIP containing Markdown sources, manifest, and source checksums.
- Standalone manifest and checksums as Release assets.
- Separate SHA-256 file for the Pack ZIP.
- catalog-entry.json with validated metadata and predictable Release asset URLs.
- Per-Pack release-checksums.sha256 covering every Pack Release asset.
- Release notes and versioned Pack tag; every newly published Pack Release must report `immutable: true`.

For the Edition:
- edition-manifest.json listing Pack IDs, versions, source commits, source counts, manifest hashes, and archive hashes.
- Deterministic aggregate ZIP containing the Edition manifest and every Pack ZIP.
- release-checksums.sha256 for the aggregate ZIP and Edition manifest.
- Versioned Edition tag and Release; every newly published Edition Release must report `immutable: true`.

The ZIP builder fixes entry ordering, timestamps, permissions, and compression settings. Existing output paths are never overwritten.

## 4. Tag collision and rerun behavior

The publisher and release workflow are intentionally idempotent:
- Before publishing any tag, the workflow checks all Pack and Edition tags.
- If a Pack tag exists, its published manifest must be byte-identical to the candidate manifest; otherwise the release is blocked and the Pack version must be incremented.
- If an Edition tag exists, its edition manifest must match the candidate composition and release-notes digest; the source commit field is ignored for this equality check because an identical snapshot may be retried from a later workflow run.
- A tag that exists without its expected Release/asset is treated as an inconsistent state and blocks publication. The workflow does not overwrite or move tags.
- Previously completed identical releases are skipped on retry. Newly missing releases are published.
- The 20 historical mutable Releases are pinned in `scripts/notebooklm/legacy-mutable-releases.json` by Release ID, publication timestamp, and each asset's ID, size, and SHA-256 digest. A mutable existing Release is accepted only when it matches that exact baseline; a new mutable Release, recreated tag, or changed historical asset fails closed.
- A failure after some Releases were created can be safely retried; completed identical Releases are skipped and the remaining releases continue.

## 5. Provenance and security

The workflow:
- runs only on main or a manual dispatch targeting main;
- uses a dedicated notebooklm-release GitHub Environment;
- grants contents:write only to the release job;
- generates GitHub build provenance attestations for the checksum-listed release artifacts;
- uses GitHub CLI with the workflow token and no PAT;
- dispatches the Pages workflow after successful publication so the public catalog is rebuilt from the newest versioned Pack Releases;
- pins checkout and attestation actions to immutable commit SHAs;
- does not push commits or modify main;
- uses the repository-wide MIT license for first-party original content and automated integrity/privacy/security checks; no separate legal, educational, or publication approval is required.

Before publishing, enable the repository-level immutable-release setting through the authorized Gateway path. Create each Release as a draft, attach and verify its complete asset inventory, then publish it. After publication, read the Release metadata and fail closed unless GitHub reports `immutable: true`. The publisher must never rewrite historical tags or assets. Configure the notebooklm-release Environment with main-branch deployment restrictions and required reviewers where the repository's plan and settings permit. GitHub Releases and their assets are public.

## 6. Public catalog

The Pages build queries GitHub Releases, selects the highest stable SemVer per Pack, downloads that Release's catalog-entry.json, validates its tag and asset URLs, and renders the catalog. It never infers publication from repository folders. The catalog displays the Pack ZIP, Release notes, archive checksum, and whether manual NotebookLM verification has passed. A Pack without a catalog entry is not shown as a downloadable Pack.

## 7. Versioning rules

- Patch: typo, clarification, metadata correction, or non-semantic repair.
- Minor: new compatible learning source, practice set, or material teaching improvement.
- Major: incompatible source schema, stable-ID semantics, Pack layout, or consumer contract.

A Pack-only change bumps only that Pack. The Edition version changes when its aggregate snapshot changes, including when a Pack version is added, removed, or upgraded. The workflow rejects same-tag content changes.

## 8. Recovery

If a workflow fails:
1. Inspect the failed job and the exact tag.
2. Do not delete, move, or force-update a published tag.
3. If a tag exists without its Release or required assets, treat it as an inconsistent publication and use a new version/tag after maintainer review.
4. If a Pack manifest differs under an existing tag, increment that Pack version.
5. If the Edition manifest differs under an existing tag, increment the Edition version.
6. Re-run the workflow after the corrected PR is merged.

A Release is not marked NotebookLM-verified unless a separate manual acceptance report passes for the exact Pack version.
