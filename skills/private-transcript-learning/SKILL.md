---
name: private-transcript-learning
description: Turn an authorized private transcript into reviewable learning objectives, original practice tasks, and evidence-aware evaluation records without exposing source or derived text.
---

# Private transcript learning

Use this skill only when an authorized private input is available through an approved secret or user-controlled local file. A genuine recording/transcript may be valuable learning evidence, but transcript authenticity does not guarantee ASR accuracy, completeness, or correct speaker attribution.

## Non-negotiable data boundary

- Never commit, print, quote, summarize, or publish the raw transcript or source-derived excerpts.
- Never put source or derived plaintext in CI logs, command arguments, exception messages, test snapshots, PRs, issue comments, telemetry, or caches.
- A workflow artifact may contain only authenticated-encryption ciphertext of private candidates, and only when encrypted with an independent, randomly generated 256-bit key supplied through a separate Actions Secret. Never upload plaintext candidates, source text, prompts, model output, or free-text summaries.
- Read source only from the approved environment variable or local file. Do not fetch a repository secret into a local process.
- Prefer local loopback inference. Do not use hosted inference, paid APIs, or remote fallback.
- Process source in memory. Keep private candidate output outside the repository, using directory mode 0700 and file mode 0600 where supported.
- Public regression fixtures must be synthetic and must not reproduce source content.
- Public reporting is limited to allowlisted aggregate metadata and fixed status fields.

## Workflow

### 1. Preflight

1. Confirm the private input is available through the approved channel without printing it.
2. Confirm the selected model is already installed locally and the provider endpoint is loopback-only.
3. Confirm output destination is outside the repository and does not already exist.
4. Verify that debug tracing, shell tracing, request-body logging, and content-bearing telemetry are disabled.
5. If any condition fails, stop without attempting a remote fallback.

### 2. Extract candidate competencies

Process the transcript in bounded segments. For each candidate, privately record:
- a concise competency label;
- the concept or communication behavior involved;
- observable evidence of successful performance;
- likely learner errors or misconceptions;
- a transferable learning objective;
- confidence and unresolved uncertainty;
- source offsets for internal traceability only.

Keep excerpts out of public output. Do not assume a candidate is accurate just because an exact source span exists: exact-span validation verifies location, not truth, ASR accuracy, or pedagogical value.

### 3. Create original practice tasks

Transform the abstract competency into a new exercise that does not reproduce transcript wording, distinctive examples, or personal details. Each task should define:
- learning objective;
- learner-facing instructions;
- response format;
- observable scoring dimensions;
- anchored performance levels;
- feedback guidance;
- provenance and limitations.

Label tasks as locally authored, unofficial practice. Do not imply that they are official IELTS questions, official answer keys, or validated IELTS scoring instruments.

### 4. Review the learning content

Keep all extracted candidates and generated tasks private and mark them `needs_review`. A qualified reviewer should assess:
- source interpretation and transcription uncertainty;
- competency relevance and transferability;
- task clarity and learner appropriateness;
- rubric observability and consistency;
- whether the exercise accidentally reproduces protected or identifying source material.

Record reviewer identity/role, rubric version, decision, rationale, and date in the private evaluation record. Do not expose source excerpts in the review report.

### 5. Evaluate outcomes separately

Maintain three independent evidence tracks:

| Track | What it establishes | What it does not establish |
|---|---|---|
| Pipeline correctness | Safe ingestion, extraction, schema validity, output isolation | Learning quality or score gains |
| Educational quality | Reviewer judgments about accuracy, relevance, clarity, and usefulness | Learner improvement |
| Learner outcomes | Change on a suitable independent assessment under a defined protocol | Automatic IELTS band equivalence |

For educational quality, use a versioned rubric, more than one independent reviewer where feasible, blinded ratings, disagreement resolution, and a documented sampling method.

For learner outcomes, define the protocol before examining results; use comparable rights-cleared pre/post tasks, a suitable sample, consistent scoring, and uncertainty reporting. Avoid teaching-to-the-test leakage by separating practice material from outcome measures. Do not claim IELTS band gains, examiner equivalence, or effectiveness without suitable independent evidence.

## Safe output contract

Private candidate records may contain source offsets and excerpts only when stored in the explicitly selected private output location. They must never be copied into the repository or uploaded as plaintext. A ciphertext-only artifact is permitted only for an explicitly authorized one-time handoff when all of these conditions hold:
- Encryption uses a separate 256-bit random key, independent of the transcript and any source-derived value.
- The key is supplied as a separately named repository Actions Secret and is never printed, committed, or included in artifacts.
- The artifact contains only the encrypted candidate payload plus allowlisted aggregate metadata; no plaintext or free-form model output.
- Retention is one day or less, and the repository's public artifact visibility is disclosed.
- The workflow fails closed if the independent key is missing or malformed. There is no transcript-derived, hardcoded, or weak fallback.

Public output may contain only:
- schema/tool versions;
- workflow status and aggregate counts;
- fixed values such as `asr_accuracy: unverified`, `human_review: pending`, `educational_assessment: not_performed`;
- methodology and limitations.

Never emit model-generated free text to public logs. Sanitize exception paths so provider errors cannot echo prompts or source content.

## Publication gate

Private-use authorization does not imply redistribution permission. Before any source-derived learning content is published, require a separately documented rights basis, content review, and explicit publication approval. Keep the original source, excerpts, summaries, and derived candidate content private unless that gate is independently satisfied.

## Completion checklist

- [ ] Source was read only through the approved private channel.
- [ ] No raw or derived plaintext entered logs, artifacts, caches, telemetry, repository files, or public discussion.
- [ ] If an artifact is required, it contains ciphertext only and uses a separate random 256-bit key with short retention.
- [ ] ASR accuracy and source provenance are represented honestly.
- [ ] Candidate competencies and practice tasks remain private and `needs_review`.
- [ ] Exercises are original and do not reproduce transcript wording or personal details.
- [ ] Human review is recorded separately from automated validation.
- [ ] Educational-quality and learner-outcome claims have independent evidence.
- [ ] No IELTS band-gain or examiner-equivalence claim is made without suitable evidence.
- [ ] Publication rights and approval are documented before any source-derived material is released.
