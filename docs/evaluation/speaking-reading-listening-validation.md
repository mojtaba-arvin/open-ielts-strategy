# Speaking, Reading, and Listening Skill validation protocol

## Purpose and evidence levels

Use this protocol to validate the three non-Writing learner-facing Skills without overstating what a text-only workflow can prove.

| Evidence level | What it checks | What it can support | What it cannot establish |
|---|---|---|---|
| Repository validation | Skill metadata, case schemas, version/lock consistency, unit tests, exact-head CI | Structural integrity and declared regression coverage | Model behavior or learner benefit |
| Synthetic behavior comparison | Same original synthetic cases with and without the selected Skill | Observed behavior on this fixed case set and configuration | General model quality, causality, or real learner outcomes |
| Private practice | A learner tries the Skill on material they may use privately and reports usefulness | Individual usability feedback and reproducible improvement ideas | Population-level effectiveness or score gains |
| Educational outcome study | A separately designed, consented, appropriately reviewed study | Only the outcomes supported by its design and sample | Generalization beyond that design |

Never combine these levels into a single accuracy or quality score.

## A. Synthetic regression comparison

Current locked baselines (2026-12-18) are recorded below. Resolve the exact tested commit from `skills.lock` for each experiment; do not rely on a floating branch or an older protocol snapshot.

The checked-in evaluation case files are the stable case inventories:

- Speaking: `skills/ielts-speaking-transcript-feedback/evals/cases.json` (v1.68.21; 137 registered source IDs; 368 cases); blank output template: [speaking results](../../templates/speaking-skill-evaluation-results.template.json) (368 rows).
- Reading: `skills/ielts-reading-strategy/evals/cases.json` (v1.8.3; 19 registered source IDs; 88 cases); blank output template: [reading results](../../templates/reading-skill-evaluation-results.template.json) (88 rows).
- Listening: `skills/ielts-listening-strategy/evals/cases.json` (v0.25.1; 28 registered source IDs; 102 cases); blank output template: [listening results](../../templates/listening-skill-evaluation-results.template.json) (102 rows).

For each Skill independently:

1. Select a fixed model/version and record its identifier, date, and settings in a private experiment note. If the interface does not expose a stable model version, record that limitation.
2. Run every case in a fresh conversation in both conditions: without the Skill and with the exact checked-in Skill text. Keep all other instructions identical.
3. Judge outputs against the expected behavior and rubric in the corresponding case. Prefer an independent human reviewer; if self-review is the only option, mark it as self-judged and exploratory.
4. Set `passed` to true only when every required rubric dimension is met. Use `score` from 0.0 to 1.0 as a descriptive partial score, not as an IELTS score or calibrated probability.
5. Keep case IDs unchanged and fill separate baseline and with-Skill result files from the matching blank template. Notes must contain no learner or third-party content.
6. Run the existing paired evaluator (replace paths with the local private result files):

```bash
python3 scripts/evaluate.py \
  --skill ielts-speaking-transcript-feedback \
  --without-skill /path/to/baseline-results.json \
  --with-skill /path/to/with-skill-results.json
```

Use `ielts-reading-strategy` or `ielts-listening-strategy` for the other Skills. The output includes descriptive resolution rates, paired improved/regressed/unchanged case counts, and mean score delta. Cases are paired by ID, not row order, so regressions remain visible even when the aggregate rate rises. It is descriptive for the selected cases, model, prompts, settings, and judging process only; do not interpret it as proof of learning gains or official band accuracy.

## B. Module-specific private practice

### Speaking transcript feedback

- Use only a transcript the learner authored or is authorized to use for private analysis, together with the learner-supplied question when available.
- Review whether feedback is grounded in the transcript, preserves the learner's meaning, and identifies useful practice actions.
- Explicitly test the boundary: text does not reveal pronunciation, accent, intonation, stress, pace, hesitation duration, or audio quality. Never claim these were heard or assessed.
- Keep the transcript, question if third-party, chat logs, and outputs private.

### Reading strategy

- Prefer learner-authored notes, paraphrases, answer attempts, and original/synthetic passages.
- Check whether explanations point to supplied evidence, distinguish contradiction from absence of information, and avoid keyword-only matching or unsupported inference.
- Do not ask the learner to paste official or paid test passages, questions, answer keys, or proprietary preparation material into public artifacts.
- Keep private passages, notes, attempts, and conversation outputs out of GitHub.

### Listening strategy

- The current Skill is text-only and has a no-audio contract. Use learner-authored notes or material the learner is authorized to use for private analysis.
- Check correction handling, speaker attribution, sequence, contrast, answer form, and treating predictions as hypotheses rather than answers.
- Do not claim to transcribe, hear, or verify an unavailable recording. Do not infer exact audio accuracy, pronunciation, or delivery from notes.
- Keep audio, transcripts, notes, screenshots, and conversation outputs private. A future audio adapter would require a separate opt-in design, rights review, consent, and retention controls; it is not part of this Skill.

For each private session, ask whether the feedback was grounded, accurate, understandable, actionable, and respectful of the learner's intended meaning. Record only non-identifying summary feedback outside the repository. Participation is optional and can stop at any time.

## C. Convert findings into safe improvements

1. Reproduce the behavior using an original synthetic example.
2. Identify whether the cause is a missing instruction, unclear priority, ambiguous input, or model variability.
3. Add or refine a regression case before changing normative Skill behavior.
4. Update the Skill version and `skills.lock` together when behavior changes.
5. Never copy a learner's distinctive wording, transcript, passage, recording, or model output into a fixture. Reconstruct the abstract behavior synthetically.
6. Run targeted checks, the complete repository suite, composition/contract validation, and exact-head CI.

Do not turn one learner's preference into a universal IELTS rule without evidence.

## Privacy and publication gate

Public artifacts may contain only original/synthetic scenarios, case identifiers, rubrics, blank templates, and genuinely non-identifying summaries that are safe to publish.

Do not commit learner essays, speaking transcripts, audio, recordings, reading passages, answer attempts, listening notes, chat transcripts, screenshots, raw model outputs tied to a learner, personal details, or third-party/official IELTS content without rights for the exact publication use.

Consent to receive feedback is not consent to publish the underlying material. Prefer a synthetic reconstruction. Keep completed experiment files private unless they contain only synthetic cases and safe, non-sensitive summaries.

## Reporting template for private practice

Keep a private note outside this repository with:

- Skill name and version:
- Module/task subtype:
- Model/interface and date (if known):
- Feedback grounded in supplied evidence: yes / partly / no
- Main issue or strategy correctly identified: yes / partly / no
- Next step actionable: yes / partly / no
- Meaning and source boundaries preserved: yes / partly / no
- Modality limitation respected: yes / not applicable / no
- One improvement request (paraphrased; no learner text):
- Reviewer type: learner / independent human / self-review

This is product feedback, not a score, benchmark certification, or educational outcome claim.
