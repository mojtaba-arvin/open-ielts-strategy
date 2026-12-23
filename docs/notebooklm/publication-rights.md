# NotebookLM Edition — Publication and Content Policy

- Status: normative release policy.
- License: repository-wide MIT license in [LICENSE](../../LICENSE).
- Related: Issue #594 and ADR-002.

## 1. First-party project content

All original project-authored content in this repository, including existing Skills, learning strategies, educational text, evaluation rubrics, synthetic examples, NotebookLM Packs, and supporting documentation, is licensed under MIT.

For a source with `content_origin: original`, or `derived` whose complete `derived_from` list contains only `project:<repo-relative-path>` references that resolve to real files inside this repository:

- `license_expression` must be `MIT`.
- `evidence_ref` must be `project-license:MIT`.
- The publisher verifies the exact SHA-256 digest, source path, source inventory, Edition/Pack scope, public Markdown/ZIP distribution, and deterministic package output.
- The publisher does **not** require a separate legal review, educational approval, privacy sign-off, human rights reviewer, or per-source publication approval.
- A merged change to the protected default branch is the normal publication authorization for first-party project-authored content.

AI assistance does not change this policy and is not a reason to block publication. Content should be independently authored, factually checked, and free of recognizable third-party protected expression. Derivatives of repository-owned Skills or other project files remain covered by MIT when every `project:` reference resolves to a real file inside the repository. Repository CI and publisher checks remain responsible for source integrity, schema correctness, deterministic output, credential detection, and private-data markers.

## 2. Third-party and user-supplied material

The MIT project license cannot grant rights the project does not hold. Do not include third-party, official IELTS, paid-course, user-supplied, or otherwise externally owned material in a public Pack unless it is independently licensed for the intended use.

If a Pack deliberately includes such material, or a derived source mixes project files with external sources, it must have source-specific evidence for the exact material and intended redistribution. Otherwise exclude it and replace it with original or synthetic project-authored content. A concrete problem in one source must not block unrelated first-party sources.

## 3. Machine-readable metadata

Every Pack source records:

- stable source ID and repository-relative Markdown path; project-derived sources use verified `project:<repo-relative-path>` references;
- content origin and language;
- exact SHA-256 digest of the source bytes;
- MIT license expression and `project-license:MIT` evidence reference for first-party content;
- exact Edition and Pack scope;
- supported formats, public audience, worldwide scope, and permitted operations.

These fields provide reproducibility and provenance. They are not a manual approval workflow.

## 4. NotebookLM product acceptance

A real NotebookLM import and study workflow is a product acceptance test, not legal or educational sign-off. It verifies that the published Markdown files can be imported, cited, retrieved, and used in Chat and Studio. A missing external NotebookLM test must not be presented as a reason to withhold the public Pack release.

## 5. Exclusions

The MIT license does not apply to third-party works, trademarks, official IELTS questions or answers, paid preparation material, or user content the project is not authorized to license. Keep those materials out of public Packs unless their own license explicitly permits the intended use. The project is not affiliated with or endorsed by IELTS Partners.
