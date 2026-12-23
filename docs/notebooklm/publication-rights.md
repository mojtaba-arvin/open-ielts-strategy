# NotebookLM Edition — Publication Rights and Approval Contract

- Status: Normative release policy.
- Related: Issue #594 and ADR-002.
- Last reviewed: 2026-12-21.

## 1. Purpose

This policy defines the minimum evidence required before any content is copied, adapted, bundled, or distributed as part of a public NotebookLM Pack. It supplements, and does not replace, the repository-wide [legal and content policy](../governance/legal-policy.md).

A successful schema check, public URL, citation, attribution, source hash, personal-use statement, or maintainer familiarity is not publication permission.

## First-party NotebookLM content — standing project grant

**This section supersedes any conflicting blanket approval requirement below for
content whose metadata has `content_origin: original`.**

Original learning sources authored specifically for `notebooklm/packs/**` are
covered by the project's standing **CC BY 4.0** publication grant in
[`LICENSE-CONTENT`](../../LICENSE-CONTENT). The publisher recognizes the exact
declaration `license_expression: CC-BY-4.0` and
`evidence_ref: project-license:CC-BY-4.0`.

For this first-party original content:
- no external rights-holder confirmation, separate legal review, manual rights
  reviewer, educational sign-off, privacy sign-off, or per-source publication
  approval is required as a routine release prerequisite;
- the source must declare its first-party origin, CC BY 4.0 grant, exact digest,
  Pack/Edition scope, and public Markdown/ZIP distribution;
- normal engineering quality controls still apply: original/synthetic examples,
  factual checks, schema and inventory validation, secret/private-data scans,
  and passing CI;
- a merged change to the protected default branch is the publication decision
  for content covered by this standing grant;
- if concrete evidence indicates third-party copying, user-supplied content,
  personal data, credentials, or uncertain ownership, isolate that specific
  source and review or replace it. Do not block unrelated first-party sources.

AI-assisted authorship is not by itself a rights defect and must never trigger a
generic legal hold. AI assistance also does not establish originality: content
must be independently authored and screened for recognizable third-party
expression. No claim is made that every AI output is copyrightable in every
jurisdiction; the project grant applies to the extent the project has rights to
grant.

Third-party, user-supplied, and source-derived material remains under the
source-specific rules below. A citation is provenance, not permission.

## 2. First-party NotebookLM content — standing project grant

**This section supersedes any conflicting blanket approval requirement below for
content whose metadata has `content_origin: original`.**

Original learning sources authored specifically for `notebooklm/packs/**` are
covered by the project's standing **CC BY 4.0** publication grant in
[`LICENSE-CONTENT`](../../LICENSE-CONTENT). The publisher recognizes the exact
declaration `license_expression: CC-BY-4.0` and
`evidence_ref: project-license:CC-BY-4.0`.

For this first-party original content:
- no external rights-holder confirmation, separate legal review, manual rights
  reviewer, educational sign-off, privacy sign-off, or per-source publication
  approval is required as a routine release prerequisite;
- the source records its first-party origin, CC BY 4.0 grant, exact digest,
  Pack/Edition scope, and public Markdown/ZIP distribution;
- normal engineering quality controls still apply: original/synthetic examples,
  factual checks, schema and inventory validation, secret/private-data scans,
  and passing CI;
- a merged change to the protected default branch is the publication decision
  for content covered by this standing grant;
- if concrete evidence indicates third-party copying, user-supplied content,
  personal data, credentials, or uncertain ownership, isolate that specific
  source and review or replace it. Do not block unrelated first-party sources.

AI-assisted authorship is not by itself a rights defect and must never trigger a
generic legal hold. AI assistance also does not establish originality: content
must be independently authored and screened for recognizable third-party
expression. No claim is made that every AI output is copyrightable in every
jurisdiction; the project grant applies to the extent the project has rights to
grant.

Third-party, user-supplied, and source-derived material remains under the
source-specific rules below. A citation is provenance, not permission.

## 2. Current repository baseline

The root MIT license applies to software only. LICENSE-CONTENT reserves existing Skills, editorial text, evaluation rubrics, and project-authored learning content outside `notebooklm/packs/**`, unless a file has a different explicit license. The first-party NotebookLM Pack exception above is already licensed; the following requirements apply to other origins and reserved materials. Therefore:

- Existing Skill files are not automatically eligible for NotebookLM redistribution.
- Summarizing, paraphrasing, reorganizing, translating, or generating derivative lessons from reserved material does not automatically clear rights.
- The owner/authorized rights holder must explicitly approve the intended publication and adaptation scope.
- Third-party works remain subject to their own rights and terms.
- No Pack may ship while a required rights decision is missing or ambiguous.

The first public Pack may use newly authored original material only after its author/rights holder and the applicable content license are recorded and approved.

## 3. Rights are scoped to operations

A rights decision must explicitly cover each intended operation. The minimum operation vocabulary is:

- read_for_internal_review
- quote
- transform_or_adapt
- redistribute_source
- redistribute_derived_content
- commercial_redistribution

Permission for one operation does not imply permission for another. In particular, permission to read or analyze a source does not imply permission to publish the source or a derivative.

## 4. Required rights record

Every publishable source unit must have a machine-readable record with these logical fields:

| Field | Requirement |
|---|---|
| content_id | Stable ID matching exactly one source unit |
| content_origin | original, third_party, user_supplied, public_domain, or derived |
| rights_holder | Identified owner or authorized licensor; not inferred from uploader |
| license_expression | SPDX identifier where applicable, or a documented project-specific license reference |
| permitted_operations | Explicit allowlist from the operation vocabulary |
| publication_status | pending, approved, denied, restricted, or expired |
| evidence_ref | Opaque reference to a private permission record or public license text |
| scope | Exact Edition and Pack IDs, content digest, Markdown/ZIP formats, worldwide territory, public audience, permitted operations, effective time, and explicit expiry/null |
| reviewer | Human maintainer who verified the evidence |
| reviewed_at | Timezone-aware ISO 8601 timestamp |
| expires_at | Explicit expiry or an approved statement that no expiry is specified |
| content_digest | SHA-256 of the reviewed source content |
| notes_public | Safe, non-confidential explanation; no private correspondence |

The public repository must not contain private contracts, email threads, identity documents, access tokens, confidential legal advice, local file paths, or raw source copies merely to prove permission. Use an opaque rights-record ID or a public HTTPS license URL without query/fragment credentials. Keep private evidence in an appropriately controlled system and publish only a non-sensitive evidence reference and the decision metadata needed for audit.

## 5. Separate approvals for non-first-party sources

For third-party, user-supplied, public-domain, and source-derived material, these are independent gates and must not be collapsed into one boolean. They are not routine prerequisites for original Pack content covered by the standing project grant:

1. Authorship/origin review: who created or supplied the material and whether the record accurately identifies it.
2. Content review: factual accuracy, clarity, instructional usefulness, and source fidelity.
3. Rights review: whether the exact intended operations are authorized.
4. Privacy review: explicit review of the exact content digest for learner submissions, transcripts, chat logs, personal data, credentials, private paths, and confidential evidence.
5. Publication approval: explicit decision to include the reviewed content digest in a public release.
6. NotebookLM acceptance: actual import, retrieval/citation, and representative workflow test for the Pack version.

A passing CI run does not replace any human gate. A learner's approval of a Skill does not grant the repository a redistribution license. A maintainer's ability to access a source does not prove that the maintainer owns it.

## 6. Fail-closed release rules for non-first-party sources

A non-first-party source is publishable only if all of the following hold. First-party original Pack sources follow the standing grant and the simplified publisher path described above:

- Its stable content ID exists exactly once.
- Its reviewed digest matches the exact bytes being packaged.
- Publication status is approved.
- The permitted operations include both the actual transformation performed and the intended public redistribution.
- The rights evidence reference resolves to a reviewed record.
- Reviewer and review timestamp are present.
- The approval scope covers the exact Edition, Pack, content digest, public audience, worldwide territory, Markdown and ZIP formats, and required operations.
- The scope is already effective and has not expired; an explicit null expiry means no expiry was specified by the rights holder.
- Derived content explicitly permits both transformation/adaptation and redistribution of derived content.
- The approval has not expired or been revoked.
- The source contains no prohibited learner-private or restricted third-party material.
- Educational review, privacy review, rights approval, and publication approval are separately recorded and bound to the exact source digest.

Block packaging and release for missing, unknown, pending, denied, restricted, or expired status; a digest mismatch; a missing evidence reference; scope mismatch; unresolved ownership; or an expired/revoked permission.

No force flag, environment variable, CI input, or maintainer convenience flag may silently bypass this gate. A deliberate exception requires a separately reviewed policy change and a documented legal basis; it is not a routine release override.

## 7. Original and synthetic content

Newly authored NotebookLM Pack content uses the standing CC BY 4.0 project grant; it does not need a new per-source license decision or external rights-holder confirmation. Record its origin, digest, and Pack scope. AI-generated is not a rights status and does not establish originality, non-infringement, factual accuracy, or permission to redistribute source-derived expression.

Examples and practice prompts should be original and synthetic. They must not reconstruct official IELTS items, answer keys, proprietary sample responses, or recognizable third-party passages. Similarity screening is a signal for human review, not proof of originality or legal clearance.

## 8. Revocation and correction

A rights holder may revoke or narrow permission. On notice:

1. Freeze new publication of affected content.
2. Identify all Packs, releases, Pages, and Drive documents containing the affected content ID/digest.
3. Remove or replace the source in a new version; never rewrite an existing immutable release.
4. Publish a correction/security-style notice when necessary.
5. Rebuild checksums and provenance.
6. Record the disposition without publishing confidential evidence.
7. For Drive sync, apply the approved removal/update workflow and report any NotebookLM copy that the integration cannot remove.

The product must explain that previously downloaded files and user-owned NotebookLM copies may not be remotely retractable.

## 9. Audit and privacy

Rights records must not leak private source IDs, local paths, private review notes, learner submissions, or confidential evidence. Audit logs should identify the content digest, decision, reviewer, timestamp, and release that consumed it. Do not retain learner content in release artifacts, CI logs, test reports, or telemetry.

## 10. Required tests

The validator must reject at least the following for all sources, with source-specific rights/review requirements applied only to non-first-party content:
- absent rights record;
- unknown publication status;
- pending/denied/restricted/expired status;
- missing or unresolvable evidence reference;
- missing reviewer or timestamp;
- digest mismatch;
- missing redistribution/adaptation operation;
- missing or mismatched scope fields, including Edition/Pack, digest, formats, territory, audience, operations, or validity window;
- duplicate content ID;
- known credential/private-key patterns and explicit private-learner-data markers;
- missing, pending, or digest-mismatched privacy review;
- attempt to package a source not present in the approved inventory.

Positive tests must cover original content with explicit license, third-party content with exact documented permission, and a valid rights record whose digest matches the packaged bytes.

## 11. Legal review boundary

The Publisher requires a separate digest-bound privacy-review approval. Automated secret and private-data marker scans are heuristic and cannot prove that a document contains no personal data; the reviewer remains responsible for semantic privacy review. This policy is an engineering control, not legal advice. Where ownership, license interpretation, statutory exceptions, contractual terms, database rights, privacy, or jurisdictional scope are uncertain, exclude the material until qualified review resolves the uncertainty. Do not treat EU/German text-and-data-mining rules or fair use as blanket public redistribution permission.
