---
name: private-transcript-learning
description: Privately transform an authorized transcript into reviewable learning objectives, practice tasks, and evidence-aware evaluation records without exposing source text or derived excerpts.
---

# Private transcript learning workflow

Use this skill only when the transcript is supplied through an explicitly authorized private input channel. Treat the source as sensitive even when the owner says it is genuine. Do not copy transcript text, quotations, excerpts, speaker details, or source-specific examples into the repository, workflow logs, artifacts, caches, issue comments, PRs, or public Knowledge Packs.

## 1. Input and isolation

- Read the source only from the designated secret/environment variable or a user-controlled local file.
- Never put source text in command-line arguments, prompts recorded by CI, exception messages, debug output, test snapshots, or telemetry.
- Prefer local loopback inference. Do not silently fall back to a hosted model or remote endpoint.
- Keep temporary processing in memory. If private candidate output is necessary, write it outside the repository with restrictive permissions (directory 0700, file 0600 where supported).
- Do not upload candidate output as a workflow artifact. Do not cache it.
- Emit only allowlisted aggregate metadata (for example: status, counts, schema version, and fixed eligibility flags). Avoid free-form model output in logs.

## 2. Transcript quality and provenance

- Record source type and provenance separately from transcript accuracy.
- A transcript being genuine does not establish that its transcription is complete or accurate. Unless independently verified against the recording, mark ASR accuracy as `unverified`.
- Treat speaker attribution, omissions, punctuation, and terminology as uncertain.
- Preserve source offsets internally for traceability, but do not expose source excerpts in public outputs.
- Do not treat transcript-derived claims as ground truth. Flag uncertain claims for human review.

## 3. Skill and learning-objective extraction

For each candidate learning item, privately identify:
- a concise skill or competency label;
- the underlying concept or communication behavior;
- observable evidence that would demonstrate the skill;
- likely learner misconceptions or failure modes;
- a practice activity that does not reproduce source wording;
- a feedback rubric with observable criteria;
- confidence and unresolved uncertainty.

Prefer transferable abstractions over transcript-specific wording. Keep candidate records private and mark them `needs_review` until a qualified reviewer verifies accuracy, pedagogical value, and suitability.

## 4. Practice-task design

Create original exercises from the abstracted competency, not by copying transcript passages. Each task should specify:
- learning objective;
- learner instructions;
- expected response format;
- scoring dimensions and anchored performance levels;
- feedback guidance;
- answer/assessment provenance.

Do not invent an official IELTS question, official band descriptor, examiner judgment, or answer key. Clearly label any locally authored practice as unofficial and experimental. A transcript alone is not evidence that a task reflects IELTS test content or scoring standards.

## 5. Educational evaluation

Separate these claims:
1. **Pipeline correctness:** the system safely ingests and transforms the private input.
2. **Content quality:** reviewers judge extracted objectives and exercises for accuracy, relevance, clarity, and pedagogical usefulness.
3. **Learner outcome:** learners demonstrate improvement on an independently designed, rights-cleared assessment.

A successful extraction run proves only pipeline execution. It does not prove educational quality or score improvement. To evaluate quality, use a versioned rubric, multiple independent reviewers where feasible, blinded ratings, disagreement resolution, and a documented sampling method. To evaluate learner improvement, use a preregistered or otherwise fixed protocol, comparable pre/post assessments, adequate sample size, and an analysis that reports uncertainty and limitations. Do not claim IELTS band gains or examiner equivalence without suitable independent evidence.

## 6. Safe reporting contract

Allowed public reporting:
- workflow/test status;
- aggregate counts that cannot reveal source content;
- schema and tool versions;
- fixed status values such as `asr_accuracy: unverified`, `human_review: pending`, and `educational_assessment: not_performed`;
- documented methodology and limitations.

Never report:
- raw transcript or excerpts;
- source-specific summaries, examples, or generated exercises;
- model prompts/responses containing source material;
- per-speaker content or distinctive phrases;
- private candidate JSON or derived content.

Before any publication of source-derived learning content, require a separately documented rights basis and explicit publication approval. Private use authorization is not publication permission.

## 7. Completion checklist

- [ ] Source is read only through the approved private channel.
- [ ] Logs, artifacts, caches, and telemetry contain no source or derived text.
- [ ] Transcript accuracy and provenance are represented honestly.
- [ ] Candidate skills and tasks remain private and `needs_review`.
- [ ] Human review is recorded separately from automated checks.
- [ ] Educational-quality claims are supported by reviewer evidence.
- [ ] Learner-outcome claims are supported by an independent evaluation design.
- [ ] No source-derived content is published without rights review and explicit approval.
