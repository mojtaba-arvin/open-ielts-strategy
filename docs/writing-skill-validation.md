# Writing Feedback Skill validation protocol

## Purpose and evidence levels

Use this protocol to improve the learner experience without confusing different kinds of evidence.

| Level | What is checked | What it can support | What it cannot establish |
|---|---|---|---|
| Repository validation | Skill metadata, case schemas, composition, unit tests, exact-head CI | Structural integrity and declared regression coverage | Model response quality or learner benefit |
| Synthetic behavior comparison | Same original synthetic cases, run with and without the Skill, judged against explicit rubrics | Observed behavior on this fixed case set | General model quality, causality, or real learner outcomes |
| Private practice session | A learner tries the Skill on their own work and reports usefulness/correctness | Individual usability feedback and concrete improvement ideas | Population-level effectiveness or score gains |
| Educational outcome study | A separately designed, consented, appropriately reviewed study | Only the outcomes its design and sample can support | Automatic generalization beyond that design |

Never combine these levels into one “accuracy” or “quality” score.

## A. Run the synthetic regression comparison

The repository case suite is the stable test set. It currently lives at `skills/ielts-writing-feedback/evals/cases.json`.

Current repository baseline (2026-12-18): Writing Feedback v0.41.12, 66 registered source IDs, 204 unique cases, and a matching 204-row blank result template. Resolve the exact commit SHA from `skills.lock` for every experiment; this protocol is not a substitute for recording the tested commit.

1. Choose a fixed model/version and record its identifier, date, and relevant settings in a private experiment note. If the interface does not expose a stable model version, record that limitation.
2. Use a fresh conversation for each case and condition. Do not reuse hidden conversation context.
3. Resolve the Writing Skill version from the `ielts-writing-feedback` entry in `skills.lock`. Supply the exact `SKILL.md` contents from the commit being evaluated; record the Skill version and 40-character commit SHA in the private experiment note. Do not use an older version copied from this protocol or a floating branch URL. Run the exact case input once without the Writing Skill and once with that exact Skill text. Keep all other instructions identical.
4. Judge each output against that case's expected behavior and rubric. Prefer a human reviewer who did not author the response; if only self-review is available, mark the result as self-judged and treat it as exploratory.
5. Set `passed` to true only when every required rubric dimension is met. Use `score` from 0.0 to 1.0 as a descriptive partial score; do not treat it as an official IELTS or calibrated probability. Write only short, non-sensitive notes.
6. Copy the blank result array from `templates/skill-evaluation-results.template.json` into two separate local files, for example `baseline-results.json` and `with-skill-results.json`. Fill each file using the exact same case IDs. Do not commit completed result files unless they contain only synthetic inputs and non-sensitive summaries.
7. Run:

```bash
python3 scripts/evaluate.py \
  --skill ielts-writing-feedback \
  --without-skill /path/to/baseline-results.json \
  --with-skill /path/to/with-skill-results.json
```

The evaluator reports descriptive resolution rates and their difference, plus paired improved/regressed/unchanged case counts and the mean score delta. Pairing is by case ID, not row order. These transitions help expose regressions that an aggregate rate can hide; they remain descriptive only. The result is valid only for the selected cases, model, prompts, settings, Skill revision, and judging process. A positive difference is not proof that the Skill caused better learning or predicts an IELTS score.

## B. Run one private learner practice session

Use the approved Writing Skill version recorded in `skills.lock` at the commit selected for the session. Attach or paste the complete matching Skill file; a GitHub URL alone does not activate it. Record the Skill version and commit SHA in the private note.

1. Choose one task the learner actually wants to practice. Cover the relevant subtype: Academic Task 1 report, General Training Task 1 letter, or Task 2 essay.
2. The learner supplies only work they are comfortable processing. Do not request identity, contact details, school, employer, candidate number, or unrelated personal history.
3. Ask for feedback using the Skill's output contract. If a prompt, chart, task subtype, or draft is missing, verify that the Skill asks for the needed clarification or states its limitation.
4. The learner reviews the feedback for correctness, clarity, relevance, tone, and usefulness. They can reject any suggestion that changes their intended meaning.
5. Ask for one targeted revision based on the learner's feedback, then check whether the response actually changes in the requested way.
6. Record only a short, non-identifying summary in the learner's own private notes. Keep the essay, prompt if third-party, chat transcript, screenshots, model outputs, and any identifying details out of this public repository.

Optional learner feedback questions:
- Did the feedback identify the most important issue in your draft?
- Was each observation supported by something in your text?
- Were suggestions understandable and practical?
- Did any suggestion change or misrepresent your intended meaning?
- Did the Skill ask for missing context instead of guessing?
- What single change would make the next session more useful?

A learner may skip any question or stop at any time. Participation is not required to use the Skill.

## C. Convert findings into safe improvements

A finding is actionable when it identifies a reproducible behavior, the relevant Skill rule, and a proposed change. Before changing the Skill:

- Reproduce the behavior with an original synthetic example.
- Decide whether the cause is a missing instruction, unclear priority, ambiguous input, or model variability.
- Add a regression case before changing the instruction.
- Update the Skill version and `skills.lock` together.
- Keep the original learner submission and full model output private; write a synthetic fixture that tests the same abstract behavior without copying distinctive text.
- Re-run the targeted case suite, full repository validation, composition, unit tests, and exact-head CI.

Do not turn a single learner preference into a universal IELTS rule. Record it as an optional preference unless there is a justified, generalizable behavior contract.

## Privacy and publication gate

The public repository may contain only original/synthetic prompts, synthetic drafts, evaluation rubrics, blank templates, and non-identifying aggregate summaries that are safe to publish.

Do not commit:
- learner essays, letters, drafts, or revisions;
- chat transcripts, screenshots, audio, or speech transcripts;
- raw model outputs tied to a learner;
- names, contact details, candidate numbers, school/employer identifiers, or progress histories;
- third-party or official IELTS content without explicit rights for the exact publication use.

A learner's consent to receive feedback is not consent to publish their work. If publication of any learner-derived material is ever proposed, obtain explicit informed permission for that exact content and use, confirm applicable rights, and minimize or transform it. Prefer a synthetic reconstruction instead.

## Reporting template

For a private session, keep a note outside this repository with only:

- Skill version and commit SHA:
- Task subtype:
- Model/interface and date (if known):
- Was the feedback grounded in supplied evidence? yes / partly / no
- Was the highest-priority issue identified? yes / partly / no
- Was the next step actionable? yes / partly / no
- Did the Skill preserve intended meaning? yes / partly / no
- Did it ask for missing context when needed? yes / not applicable / no
- One improvement request (paraphrased; no learner text):
- Reviewer type: learner / independent human / self-review

This note is descriptive product feedback, not a score, benchmark, or educational outcome claim.
