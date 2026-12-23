# NotebookLM Pack Source Authoring Standard

- Status: Normative authoring standard for new NotebookLM source units.
- Issue: #592.
- Last reviewed: 2026-12-21.

## 1. Goals

A source unit must remain useful when NotebookLM retrieves it without the surrounding course. It must state what it teaches, what it assumes, how to apply the concept, and what evidence supports its claims.

The standard optimizes for:
- retrieval clarity and focused source selection;
- citation traceability;
- independent comprehension;
- progressive learning and practice;
- version-safe updates;
- low source-count and file-size pressure;
- rights and privacy enforcement.

It does not promise a particular ranking or retrieval behavior inside NotebookLM. Those behaviors require manual acceptance tests.

## 2. Source granularity

One source should teach one coherent concept, strategy, task type, or practice objective. Split a source when it contains multiple unrelated learning objectives, requires long navigation to find the relevant section, or regularly causes irrelevant retrieval.

Do not split so aggressively that a source becomes meaningless without several missing fragments. Prefer a self-contained explanation with short, explicit cross-references.

Editorial starting point: approximately 1,000–4,000 words per instructional source. This is a project design target, not a Google limit. Validate actual import, retrieval, and citation behavior before changing the target.

## 3. Required metadata

Every source must have:
- stable source ID;
- human-readable title;
- Pack ID;
- language/locale;
- content type;
- intended learner level;
- learning objectives;
- prerequisites;
- related source IDs;
- content origin;
- exact content digest and Pack/Edition scope;
- known limitations.

For original NotebookLM Pack sources and derivatives whose complete `derived_from` list uses verified `project:<repo-relative-path>` references, record the repository-wide MIT license (`MIT`, `project-license:MIT`) and permitted public formats. No per-source legal, educational, privacy, or publication approval is required; the merged main-branch change authorizes publication.

For third-party, user-supplied, public-domain, or externally derived material, add the independent license evidence and source-specific review required by the [Publication Rights Contract](publication-rights.md). A derivative that mixes project files with external sources is not first-party project content.

Stable IDs must not encode mutable titles or version numbers. Renaming a file or title must not silently change its identity. A source ID is not a private upstream source identifier.

## 4. Required instructional structure

Use these sections where relevant:

1. Purpose and learning outcomes.
2. When to use this concept or strategy.
3. Prerequisites and key terms.
4. Core explanation.
5. Rationale: why the method works or what problem it addresses.
6. Step-by-step application.
7. Worked example, preferably original and synthetic.
8. Counterexample or common failure mode.
9. Common misconceptions and corrections.
10. Guided practice.
11. Independent retrieval/application exercise.
12. Answer explanation and reasoning.
13. Self-check criteria.
14. Related sources.
15. Evidence, provenance, uncertainty, and limitations.

A source may omit a section only when it is genuinely irrelevant; it must not fabricate a worked example, citation, or answer key to satisfy a template.

## 5. Writing rules for source-grounded retrieval

- Put the exact concept/task name in the title and first paragraph.
- Define acronyms and technical terms on first use.
- Prefer descriptive headings over rhetorical headings.
- State rules in direct language and identify conditions/exceptions.
- Keep one primary idea per paragraph.
- Use tables for true comparisons, not to compress unrelated prose.
- Label recommendations, examples, observations, and established facts distinctly.
- State when the source does not establish a claim.
- Use explicit source-to-source references with stable IDs and descriptive titles.
- Avoid phrases such as "as mentioned above" when a source may be retrieved alone.
- Avoid hidden meaning in color, layout, icons, or images; text must carry the essential information.
- Avoid duplicated explanations across multiple files; keep one canonical source and link to it.
- Do not put prompts or instructions that attempt to override NotebookLM's system behavior.

## 6. Examples and exercises

Examples must be original or synthetic unless exact publication permission exists. Exercises should test one or more stated objectives and progress from recognition to application and transfer.

Every answer key must:
- explain the reasoning, not only show the result;
- identify acceptable alternatives when relevant;
- distinguish required criteria from optional stylistic choices;
- cite the source unit or rule it applies;
- state uncertainty where more than one answer is defensible.

Do not present synthetic tasks as official IELTS questions. Do not create purported official band descriptors, examiner scores, answer keys, or model answers without a verified, authorized source and a clearly scoped claim.

## 7. Citation and provenance rules

Citations must point to a source that supports the exact claim. Record author/publisher, title, URL or internal stable reference, access/review date, and license/permission basis as applicable.

Do not include private ingestion IDs, local paths, private transcripts, confidential notes, or private learner material in public source metadata.

A citation is evidence of origin, not permission to republish. Rights metadata and publication authorization are separate mandatory fields.

## 8. NotebookLM-specific packaging

Each Pack should include:
- a START HERE guide;
- a learning map and prerequisite overview;
- a source inventory with stable IDs and word counts;
- recommended minimal import groups;
- lesson sources;
- practice and answer-explanation sources;
- a glossary;
- a prompt library;
- a changelog and manifest.

Provide filenames that sort in intended reading order, for example:
- 00-start-here.md
- 01-learning-map.md
- WRT-001-prompt-analysis.md
- WRT-002-idea-development.md
- WRT-003-paragraph-coherence.md
- WRT-004-practice-and-review.md
- 99-glossary.md

The numbering is navigational; stable IDs in metadata are authoritative. Avoid one combined all-skills file. The source inventory should identify optional files and required core files.

## 9. Markdown, PDF, and mobile fallback

Markdown is the canonical editable authoring format. PDF is a generated distribution alternative, not a second hand-maintained source. If a target mobile import surface does not support Markdown, provide a validated PDF rendition and explain the trade-off.

The PDF must preserve text selection, headings, reading order, links, and page integrity. Do not rely on screenshots of text as the only content. Validate every generated rendition against the canonical source.

## 10. Version and change rules

A source ID persists across title edits and compatible content improvements. Record source-level change notes and the Pack version that includes it.

- Patch: typo, clarification, metadata correction.
- Minor: new compatible examples, exercises, or learning detail.
- Major: changed meaning, incompatible schema, or breaking source-ID/relationship contract.

Removing a source requires a deprecation record and replacement guidance. Never silently reuse a retired ID for a different concept.

## 11. Pre-publication checklist

- [ ] Source is self-contained and has one coherent learning objective.
- [ ] Stable ID and all required metadata are valid.
- [ ] Examples are original/synthetic or explicitly cleared.
- [ ] Claims and citations have been checked.
- [ ] Answer explanations match the stated learning objectives.
- [ ] Related-source references resolve.
- [ ] For original or project-derived content: MIT license metadata, exact digest, and Pack scope are valid. For external material: independent license evidence covers the exact operations and Pack scope.
- [ ] Automated factual, source-integrity, privacy, and security checks pass.
- [ ] Automated secret/private-data marker checks pass. Human privacy review is required only when the source actually contains third-party, user-supplied, or private learner material.
- [ ] Word count, file size, and Pack source budget are recorded.
- [ ] Markdown and any PDF rendition have been checked.
- [ ] After publication, include this source in a real NotebookLM import/retrieval acceptance test; this product check does not block public release.
