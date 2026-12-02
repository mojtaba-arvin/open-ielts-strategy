# Knowledge taxonomy and record contract

The taxonomy is intentionally broad. One transcript may yield many records
across multiple skills and levels. Capture granular details; do not force every
record into a strategy.

## Controlled vocabularies

### knowledge_type
`principle`, `rule`, `heuristic`, `technique`, `procedure`,
`decision_rule`, `definition`, `distinction`, `taxonomy`, `rationale`,
`causal_claim`, `mental_model`, `example_pattern`, `language_pattern`,
`discourse_move`, `warning`, `anti_pattern`, `misconception`,
`limitation`, `exception`, `counterexample`, `diagnostic`, `feedback_method`,
`practice_activity`, `assessment_cue`, `interaction_dynamic`,
`micro_observation`, `open_question`.

### IELTS skill and dimensions
Skills: `speaking`, `writing`, `reading`, `listening`, `grammar`,
`vocabulary`, `pronunciation`, `fluency`, `coherence`, `test_strategy`,
`general`. Multiple values are allowed. Add finer topics in `topics`, not by
inventing new top-level skill names for every episode.

### evidence_status
`source_says`, `agent_interpretation`, `externally_verified`,
`unverified`, `uncertain_transcription`, `contradicted`.

### review_status
`draft`, `needs_review`, `human_reviewed`, `rejected`.
Review state never implies publication approval.

### confidence
A qualitative value: `high`, `medium`, `low`, `unknown`. Confidence is
confidence in the extraction/interpretation, not truth or official validity.

### relationship_type
`supports`, `elaborates`, `requires`, `prerequisite_of`, `complements`,
`alternative_to`, `conflicts_with`, `example_of`, `applies_to`,
`derived_from`, `supersedes`, `same_as`.

The machine-readable contract is `schemas/private-knowledge-item.schema.json`.
It describes private authoring records only and is not a publication approval.

## Required private record fields

```json
{
  "id": "local-stable-item-key",
  "title": "Original concise title",
  "principle": "One atomic, paraphrased takeaway",
  "explanation": "A self-contained explanation in original wording",
  "knowledge_type": "technique",
  "skills": ["speaking", "pronunciation"],
  "topics": ["accent", "intelligibility"],
  "subtopics": ["clear-enunciation"],
  "learner_levels": ["intermediate", "advanced"],
  "learner_problem": ["speech is difficult to understand"],
  "applicability": {
    "when_to_use": ["listener regularly mishears target sounds"],
    "steps": ["identify the sound", "practise it in context"],
    "when_not_to_use": ["do not imitate an unfamiliar accent"]
  },
  "rationale": {
    "source_claim": "The source's paraphrased rationale",
    "agent_interpretation": "Optional distinct inference",
    "causal_strength": "qualified"
  },
  "limitations": ["does not establish an IELTS band outcome"],
  "common_mistakes": ["changing accent instead of addressing clarity"],
  "original_assets": {
    "examples": [],
    "contrastive_examples": [],
    "non_examples": [],
    "exercises": [],
    "feedback_rubric": []
  },
  "evidence_status": "source_says",
  "evidence_note": "Unverified official-policy claims remain flagged",
  "source_ref": {
    "source_id": "private-user-source-id",
    "section_ref": "private-local-section-pointer"
  },
  "confidence": "medium",
  "review_status": "needs_review",
  "keywords": ["accent", "clarity", "pronunciation"],
  "questions_answered": ["Does accent need to be changed?"],
  "relationships": [],
  "open_questions": []
}
```

The JSON above is a field illustration, not a transcript fixture or published
record. Private source IDs and section pointers must remain outside GitHub.

## Completeness dimensions

Every transcript should be inspected for: facts/claims, recommendations,
procedures, definitions, examples-as-patterns, contrasts, warnings, exceptions,
misconceptions, learner/examiner behavior, diagnostics, exercises, terminology,
small observations, rhetorical/discourse patterns, uncertainty, and follow-up
questions.

## Granularity rules

- One independently useful idea per record.
- Preserve qualifiers (often, sometimes, may, only if) because they change scope.
- Split a claim from its rationale and from the resulting technique.
- Keep a source's questionable claim as a source claim; add a separate
  verification record rather than silently rewriting it.
- Repeated points can be consolidated but record that repetition reinforces
  emphasis; do not duplicate identical cards.
- Keep contradictory advice as separate records with a `conflicts_with` edge.
- Original examples must be labelled as generated assets, never source examples.

## Retrieval facets

Index each record by skill, topic, subtopic, knowledge type, level, learner
problem, context, evidence status, keywords, and related questions. A query
such as "how do I sound clear without changing my accent?" should retrieve both
the principle and the practical pronunciation diagnostics.
