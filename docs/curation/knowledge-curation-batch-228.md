# Batch 228 — Trace existing Speaking evaluations to reviewed source records

## Scope

This change links six already-reviewed private source records to eight existing synthetic behavioral evaluation cases. It does not add learner-facing source-derived content.

- Vocabulary acquisition: learn a manageable set in context and retrieve it in original spoken responses rather than memorizing long disconnected lists.
- Direct task response: answer the supplied question before adding a story or supporting detail.
- Answer variety: review repeated openings across multiple responses and vary them according to communicative function rather than using a memorized phrase list.
- Idiom integrity: preserve established fixed wording and do not insert unrelated vocabulary into an idiomatic chunk.
- Part 1 topic changes: reset to the new question instead of carrying the previous topic forward.
- Risk vocabulary: distinguish calculated risk from a leap of faith, and choose risk expressions according to the stage and meaning being described.

## Existing evaluation cases linked

- `topic-vocabulary-learned-in-context` — `TR-1505`
- `speaking-active-retrieval-from-new-vocabulary` — `TR-1505`
- `speaking-answer-topic-drift` — `TR-1634`
- `answer-opening-variety-post-practice-audit` — `TR-1638`
- `idiom-fixed-chunk-integrity` — `TR-1523`
- `speaking-part1-reset-after-topic-change` — `TR-1584`
- `speaking-risk-calculated-versus-leap-of-faith` — `TR-1610`
- `speaking-risk-expression-matches-stage` — `TR-1610`

Opaque source IDs: `TR-1505`, `TR-1634`, `TR-1638`, `TR-1523`, `TR-1584`, `TR-1610`.

## Source handling

No transcript text, captions, quotations, source filenames, URLs, or private paths are copied. The existing evaluation prompts, expected behaviors, and rubrics remain unchanged; only source provenance metadata is added. The change only adds provenance links to existing synthetic evaluations and bumps the affected Skill version.
