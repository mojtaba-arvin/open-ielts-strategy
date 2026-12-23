# Pronunciation Practice Skill validation protocol

## Purpose and evidence levels

Validate Pronunciation Practice v0.6.4 without confusing text-based coaching checks with evidence about a learner's actual speech.

| Evidence level | What it checks | What it can support | What it cannot establish |
|---|---|---|---|
| Repository validation | Skill metadata, source-ID/version parity, case schema, blank-template parity, unit tests, exact-head CI | Structural integrity and declared regression coverage | Model behavior or learner benefit |
| Synthetic behavior comparison | Same original synthetic cases with and without the exact Skill | Observed behavior on this fixed case set and configuration | Actual pronunciation, general model quality, causality, or learner outcomes |
| Private practice | A learner practises one target using their own recording and reviews it | Individual usability feedback and observable target-specific practice notes | Population-level effectiveness or score gains |
| Educational outcome study | A separately designed, consented, appropriately reviewed study | Only outcomes supported by its design and sample | Generalization beyond that design |

Never combine these levels into one accuracy or quality score.

## A. Synthetic regression comparison

The stable case inventory is `skills/ielts-pronunciation-practice/evals/cases.json` (35 cases; 11 registered source IDs). The matching blank result file is [pronunciation results](../../templates/pronunciation-skill-evaluation-results.template.json).

1. Resolve the exact Pronunciation Practice version and source IDs from `skills.lock`; supply the matching `skills/ielts-pronunciation-practice/SKILL.md` from the commit under test.
2. Select a fixed model/version and record its identifier, date, and settings in a private experiment note. If the interface does not expose a stable version, record that limitation.
3. Run each case in a fresh conversation in both conditions: without the Skill and with the exact checked-in Skill text. Keep all other instructions identical.
4. Judge each response against the expected behavior and rubric in the case. Prefer an independent human reviewer; mark self-review as exploratory.
5. Set `passed` to true only when every required rubric dimension is met. Use `score` from 0.0 to 1.0 as a descriptive partial score, not as an IELTS score or calibrated probability.
6. Fill separate baseline and with-Skill result files from the blank template, preserving every case ID. Keep notes short and free of learner or third-party content.
7. Run the existing evaluator:

```bash
python3 scripts/evaluate.py \
  --skill ielts-pronunciation-practice \
  --without-skill /path/to/baseline-results.json \
  --with-skill /path/to/with-skill-results.json
```

The evaluator reports descriptive resolution rates, paired improved/regressed/unchanged case counts, and mean score delta by case ID. These fixed-suite transitions can reveal regressions but do not establish actual pronunciation, learner benefit, or causal effectiveness. Output remains descriptive only for the selected cases, model, prompts, settings, Skill revision, and judging process.

## B. Private pronunciation practice

- Use one learner-selected target at a time: a sound, grammatical ending, lexical or sentence stress feature, thought group, rhythm, or intonation feature.
- Use only learner-owned or independently authored practice text and audio the learner is authorized to use.
- Review whether the explanation and drill are accurate, narrow, intelligible, and suitable for the learner's stated English variety.
- If the assistant interface cannot access or analyse the recording, state that limitation and use a learner-side replay checklist. Never imply that audio was heard or assessed when it was not.
- Do not infer pronunciation errors from spelling, transcript text, first-language identity, or accent.
- Keep recordings, transcripts, chat logs, and raw model outputs private. Record only a non-identifying summary outside the repository.

## C. Modality and claims boundary

Text-only synthetic cases can test target selection, explanations, practice design, routing, accent sensitivity, and whether the Skill respects the text/audio boundary. They cannot establish actual sound production, stress, rhythm, intonation, or intelligibility in a learner's recording.

A real audio review is a separate observation and requires an interface that actually exposes the audio to a qualified reviewer. Do not treat synthetic case results or a learner's self-report as an independent pronunciation assessment. Do not assign an official IELTS pronunciation band or promise a score increase.

## D. Safe improvements

1. Reproduce the behavior with an original synthetic case.
2. Identify whether the cause is a missing instruction, unclear priority, ambiguous input, or model variability.
3. Add or refine a regression case before changing normative Skill behavior.
4. Update the Skill version and `skills.lock` together, including exact source-ID parity.
5. Keep learner recordings, transcripts, and distinctive wording out of public fixtures.
6. Run the targeted evaluator, complete repository validation, and exact-head CI.

Consent to receive feedback is not consent to publish the underlying material. Prefer synthetic reconstruction and keep completed experiment files private unless they contain only safe synthetic inputs and non-sensitive summaries.
