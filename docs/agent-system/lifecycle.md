# Agent lifecycle and design patterns

## Canonical pipeline

| Stage | Responsibility | Required output | Failure behavior |
|---|---|---|---|
| Intake | establish source, ID, metadata, chunk completeness | source envelope | wait/request missing input |
| Route | select orchestrator and specialists | route decision | abstain or ask one clarification |
| Segment | map headings, topics, sequence, uncertainty | coverage map | mark missing/garbled spans |
| Atomize | extract one reusable point per item | atomic inventory | retain unresolved claims |
| Enrich | add applicability, steps, caveats, examples, exercises | typed knowledge items | unknown fields stay unknown |
| Verify | separate source claims from external facts | evidence labels | unverified by default |
| Relate | deduplicate and connect items | typed graph edges | preserve contradictions |
| Audit | inspect coverage, privacy, rights, originality | quality report | do not claim exhaustive if gaps |
| Package | create private conversation response | structured inventory | continue in numbered batches |
| Reuse | retrieve for study, practice, feedback | evidence-attributed answer | state evidence gap |
| Publish | independently approved public records | pack release | deny by default |

## Design patterns

### Pipeline pattern
Stages are ordered and each has a clear input/output contract. Do not jump from
raw transcript directly to a polished lesson without an intermediate atomic
inventory and audit.

### Orchestrator–specialist pattern
A lightweight orchestrator determines which skills are needed. It delegates
transcript extraction to the curator and domain-specific review to Speaking,
Writing, Reading, Listening, or other future specialists. A specialist cannot
rewrite source provenance or raise approval state.

### Evidence envelope pattern
Every knowledge item carries its source reference, evidence status, confidence,
and review status. Keep source text itself outside the repository and avoid
long quotations in the conversation output.

### Atomic-card pattern
Each card expresses one principle, distinction, technique, warning, or
question. Split compound advice into separately searchable items and link them.

### Two-phase publication pattern
Content correctness review and rights/publication approval are independent.
Both are required before public release; neither can be inferred from extraction.

### Expand-without-loss pattern
Retain granular items and produce concise summaries as derived views. Never
replace the detailed inventory with only a summary.

### Contradiction-preserving pattern
Do not force agreement between conflicting speakers or claims. Keep both
positions, identify scope differences, and mark resolution as pending until
evidence supports one.

### Provenance-without-body pattern
Use source IDs and private references in conversation. GitHub artifacts must
not contain transcript bodies, private IDs, or source-derived private payloads.

## Orchestration guidance

- Invoke the curator for every completed user-provided transcript.
- Invoke domain skills only for their defined tasks; e.g. pronunciation-specific
  feedback is not inferred from a text-only transcript.
- Invoke a fact-checking step for official IELTS policy/scoring claims only
  when verification is requested or materially necessary.
- Generate original examples and exercises as a separate labelled asset type.
- If a source is split across messages, do not finalize before the completion
  marker.
