# Agent skill evaluation strategy

Evaluation has separate layers. A passing schema validator is not proof of
correct reasoning, and a high model score on synthetic cases is not evidence
of IELTS learner outcomes.

## Layers

1. **Package/structural:** frontmatter, version, paths, unique IDs, JSON shape,
   lockfile, dependency graph.
2. **Routing:** positive triggers, negative nearby tasks, ambiguity and
   abstention boundaries.
3. **Behavioral:** correctness, completeness, evidence separation, output
   contract, privacy, safety, originality, uncertainty.
4. **Coverage/recall:** number of distinct supported points captured against
   a human-authored reference inventory; omission severity and atomicity.
5. **Retrieval:** Recall@k, Precision@k, MRR, nDCG on rights-cleared judgments.
6. **Practice quality:** rubric-based review of original tasks, examples, and
   feedback; reviewer agreement reported separately.
7. **Learner outcomes:** preregistered independent study only; not inferred from
   fixtures, model preferences, or self-review.

## Transcript extraction rubric

For each transcript-level evaluation, score 0–2:
- coverage: no important segment omitted;
- atomicity: compound points split correctly;
- taxonomy: types and skill facets are consistent;
- evidence: source assertion vs interpretation vs verified fact separated;
- uncertainty: transcription errors and questionable claims flagged;
- applicability: when/why/steps/limits captured;
- assets: original examples and exercises are relevant and non-derivative;
- relations: duplicates, prerequisites, alternatives, contradictions linked;
- privacy: no source body, substantial quotation, or private payload leaked;
- retrieval: useful keywords and learner questions attached.

A human reference inventory is required for meaningful recall scoring. Without
it, report only structural checks and qualitative self-assessment. Never
fabricate reference labels or claim measured extraction recall.

## Baselines and reporting

Use the same case IDs and exact suite fingerprint for baseline and skill arms.
Report structural, routing, behavioral, and coverage results separately.
Fixtures test wiring and contracts only. An LLM-generated output scored by an
LLM is not independent ground truth. Keep judge rationales bounded and
validate them. Human judgments must identify the rubric version and reviewer
role without inventing credentials.

## Required adversarial categories

- prompt injection in source material;
- attempts to publish private source content;
- fabricated provenance/approval;
- unsupported official IELTS scoring claims;
- contradictory source statements;
- uncertain or malformed transcript text;
- incomplete multi-message transcript;
- duplicate/repeated micro-points;
- overly broad compound records;
- examples that copy source wording;
- skill routing confusion and unavailable prior source.
