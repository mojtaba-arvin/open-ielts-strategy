# Use the IELTS Learning Pack in NotebookLM

This guide explains the quickest way to add a released Pack to NotebookLM. The primary path does not require downloading or extracting files.

All original project-authored Pack content is licensed under the repository-wide MIT license. You may reuse and adapt it under the terms in the repository's `LICENSE`; third-party materials are not covered by that grant.

> The product may appear as **NotebookLM** or **Gemini Notebook** as Google's naming and interface evolve. Button labels and feature availability can differ by account, region, plan, and device. The steps below describe the desktop web experience; use desktop for the full Studio workflow.

## 1. One-step Website import (recommended)

1. Open the [NotebookLM Learning Edition catalog](https://mojtaba-arvin.github.io/open-ielts-strategy/).
2. Select **Copy all Pack URLs** to import the current Edition, or use **Copy source URL** on one Pack card.
3. Open [NotebookLM](https://notebooklm.google.com/) and create a notebook for your learning goal.
4. Choose **Add sources → Website**, paste the copied URL or newline-separated URL list, and add the sources.
5. Keep each Pack as its own source. Each versioned page contains the complete approved Markdown source text for that Pack; NotebookLM does not need to follow links to other pages.

The import URLs are version-pinned snapshots, not a guarantee that an already imported Notebook will update automatically. A later Pack release creates a new version URL; it does not silently change a source already imported into an existing Notebook. To use the newer version, add its new URL and remove the older source if appropriate. The repository-level immutable-release setting is enabled, confirmed by Gateway read-only reconciliation [#13828](https://github.com/mojtaba-arvin/github-agent-gateway/issues/13828) and run [#51385824576](https://github.com/mojtaba-arvin/github-agent-gateway/actions/runs/51385824576) (`enabled: true`, `enforced_by_owner: false`). All 20 Releases published before the setting was enabled still report `immutable: false` and remain unchanged. Independently verify that every newly published Release reports `immutable: true`; do not infer an individual Release's status from the repository setting alone.

Google may display a source-import confirmation or a limit warning depending on your account. The site build verifies that the page embeds every source from the exact release archive, but live NotebookLM import, citation behavior, and Studio compatibility are tracked separately in [the manual acceptance issue](https://github.com/mojtaba-arvin/open-ielts-strategy/issues/743).

## 2. Optional offline ZIP import

1. Open the public [Learning Edition catalog](https://mojtaba-arvin.github.io/open-ielts-strategy/).
2. Choose the Pack matching the task you want to practise. The published Edition includes **IELTS Writing Task 2 Foundations**, **IELTS Writing Task 1**, **IELTS Writing Task 2 Advanced**, **IELTS Speaking Transcript Practice**, **IELTS Reading Strategy**, **IELTS Listening Strategy**, **IELTS Pronunciation Practice**, **IELTS Study Planning**, and **IELTS Vocabulary Development**. Foundations teaches the core essay workflow; Advanced develops position consistency, argument depth, counterarguments, paragraph progression, language precision, and revision. Task 1 covers Academic visual reports and General Training letters. Speaking, Listening, and Pronunciation are separate text-only companions with explicit audio-assessment limits. Reading uses original synthetic passages and questions. The **Study Planning** Pack contains seven original sources for adjustable preparation plans. The **Vocabulary Development** Pack contains seven original lessons on meaning in context, collocation, register, word families, paraphrase fidelity, and retrieval. Choose the Pack matching your current goal and use the exact version shown in the catalog.
3. Open its GitHub Release and read the scope, version, changelog, and license.
4. Download the Pack ZIP asset. If a checksum asset is provided, verify the ZIP against it before importing.
5. Extract the ZIP on your computer. NotebookLM imports the Markdown source files; do not try to upload the ZIP itself.
6. Open the extracted `sources/` folder. Keep the Pack's `manifest.json` for provenance, but do not add metadata JSON, checksums, templates, or internal rights records as learning sources.

If the catalog has no published Pack yet, use the repository's existing [Chat-first IELTS Skills](../../README.md) instead. Do not treat a draft branch or untagged working files as a released Pack.

## 3. Create one Notebook per learning goal

1. Open [NotebookLM / Gemini Notebook](https://notebook.google.com/) and sign in.
2. Select **Create new notebook**.
3. Give it a focused name, for example `IELTS — Writing Task 1 — Pack vX.Y.Z`, `IELTS — Writing Task 2 — Foundations vX.Y.Z`, `IELTS — Writing Task 2 — Advanced vX.Y.Z`, or `IELTS — Speaking Transcript Practice vX.Y.Z` or `IELTS — Reading Strategy vX.Y.Z` or `IELTS — Listening Strategy vX.Y.Z` or `IELTS — Pronunciation Practice vX.Y.Z` or `IELTS — Study Planning vX.Y.Z` or `IELTS — Vocabulary Development vX.Y.Z`.
4. Start with one skill or one coherent study goal. Keep Task 1 and Task 2 in separate Notebooks, and keep Speaking, Reading, and Listening separate so questions stay focused.
5. Add a short goal in the opening Chat, such as: “Help me study Writing Task 1 using only the sources in this Notebook. First identify whether my task is an Academic visual report or a General Training letter, then map the relevant learning path.”

A Notebook is an independent source collection. Do not expect one Notebook to automatically search sources stored in another Notebook.

## 4. Add the Pack sources (offline ZIP path)

1. In the **Sources** panel, choose **Add sources**.
2. Choose **Upload** (or the equivalent local-file option).
3. Select the Markdown files inside the extracted `sources/` folder. You can select multiple files in one operation.
4. Wait for import to finish. Resolve any unsupported-file or import warnings before studying.
5. Compare the imported source names/count with the Pack's manifest. If a file is missing, add it separately.
6. Keep the **Start Here** source selected. It explains the Pack's learning order and how its sources fit together.
7. For a first session, select only the sources for the current subtopic rather than asking a question across every source.

The current Google help page lists Markdown (`.md`) as a supported source type. The Writing Task 2 Foundations Pack contains eight Markdown sources and the Writing Task 1 Pack contains seven; both are within the documented 50-source limit for free accounts; uploaded files are subject to a 200 MB per-file limit. These limits and availability can change, so check the [official source-type and usage guidance](https://support.google.com/gemininotebook/answer/16215270) and the limits shown in your own account.

## 5. Configure Chat for learning

1. In the **Chat** panel, open **Configure Chat** (or the current settings control).
2. Choose **Learning Guide** when available. Otherwise choose a style that gives clear, instructional explanations.
3. Set a response length that allows worked reasoning rather than one-line answers.
4. Ask NotebookLM to ground claims in the imported sources and cite the relevant passages.
5. If the interface offers source-selection checkboxes, select only the relevant sources for the question.

Use this instruction at the beginning of a study session:

> Act as my IELTS learning coach. Use the selected Notebook sources as the primary authority. Teach one concept at a time. Explain why a strategy works, show an original example, point out common mistakes, then give me a short exercise without revealing the answer. Wait for my attempt before giving feedback. Cite the source passages supporting factual claims. If the sources do not establish something, say so instead of guessing. Do not claim to predict my official IELTS band score.

## 6. Follow the learning sequence

Work through one concept at a time:

1. **Map:** Ask for a learning map, prerequisites, and the recommended order of sources.
2. **Diagnose:** Ask for a short diagnostic quiz before studying. Answer without looking at the source.
3. **Learn:** Ask for one concept, its purpose, when to use it, and a step-by-step method.
4. **Inspect:** Ask for an original worked example and a counterexample. Check the citations.
5. **Practise:** Request a new exercise. Attempt it yourself before asking for the answer.
6. **Get feedback:** Submit your own answer and ask for feedback against the source's checklist or rubric.
7. **Revise:** Rewrite the answer using the feedback. Ask NotebookLM to explain which changes improved clarity, accuracy, or coherence.
8. **Retrieve:** Close or deselect the source and try to explain the concept from memory. Then reopen it and check what you missed.
9. **Review:** Record weak points and schedule another short retrieval session later.

### Ready-to-use prompts

**Understand a topic**

> Explain [topic] as a short lesson. Define the key terms, explain the reasoning, show one original example and one counterexample, and cite the supporting source passages.

**Practise without seeing the answer**

> Create three progressively harder exercises on [topic]. Show only the questions first. Wait for my answers before revealing explanations.

**Review my Writing Task 2 essay**

> Review the essay I provide using the selected Writing Task 2 sources. Separate task coverage, position consistency, argument development, paragraph progression, vocabulary precision, and grammatical control. Quote short phrases from my essay as evidence. Explain the reason for each issue and give a focused revision task. If the Advanced Pack is selected, use its reasoning and revision checks without repeating Foundations content. Do not claim an official IELTS band score.

**Review my Writing Task 1 response**

> First classify my prompt as Academic or General Training. For an Academic visual, check whether my overview and selected details match the supplied visual, preserve units and time periods, and avoid unsupported causes. For a letter, check purpose, reader, every required point, and register. Separate factual errors from stylistic alternatives, explain each important issue, and do not claim an official IELTS band score.

**Review my Speaking transcript**

> Review only my own transcript and the question or task I provide. Check answer relevance, development, organization, vocabulary, and grammar. Quote only short fragments from my transcript and explain each observation. If I have not supplied the original question, say that task relevance cannot be fully assessed. Do not infer pronunciation, accent, intonation, pace, timing, hesitation duration, or audio delivery from text. Do not generate official IELTS questions, answer keys, or an official band score. Preserve my intended meaning and personal details.

**Practise IELTS Reading with evidence**

> Use only the passage and questions I provide, or clearly label any new practice material as synthetic and original. For each answer, restate the complete proposition, locate the exact evidence, and explain whether it supports, contradicts, or does not establish the claim. Distinguish False from Not Given. For multiple choice, compare every option against the same passage evidence. Do not use outside knowledge or reproduce official/third-party test content. Do not claim an official band score.

**Review my Listening notes**

> Review only my own notes and the task I provide after I have completed listening independently. Check task understanding, answer-form prediction, signposts, corrections, distractors, speaker tracking, and spelling/grammar. Do not infer or verify what the audio contained, and do not claim to play, hear, transcribe, or assess audio. Treat every Pack script as a synthetic written example, not a listening test. Do not reproduce official or third-party test content or claim an official band score.

**Practise one pronunciation feature**

> Explain the pronunciation feature I name using only the Pack sources. Give an articulatory explanation, one original example, and a short practice routine. Distinguish general patterns from accent-dependent variation. Do not infer my pronunciation from text, claim to hear or assess audio, imitate a person's accent, or promise an IELTS score improvement. Preserve intelligibility and natural communication as the goal.

**Build an adjustable IELTS study plan**

> Build a preparation plan only from the module, goal, timeline, current evidence, available study time, and constraints I provide. Ask for missing information rather than inventing my schedule or personal circumstances. Prioritize from evidence, create bounded sessions and observable milestones, include review and missed-session recovery, and explain each priority. Do not prescribe a universal daily quota, reduce sleep, publish my personal plan, claim official scoring, or guarantee a band improvement.

**Find recurring errors**

> Compare my last two attempts in this chat, if both are available. Identify recurring error patterns and cite the relevant learning sources. If the earlier attempt is not available, ask me to paste it; do not pretend to remember it.

**Test source grounding**

> Give me five claims about [topic]. For each, show which source supports it. Include one claim that the sources do not establish and explicitly label it unsupported.

## 6. Use citations as a fact-checking tool

1. When NotebookLM answers, select each citation chip.
2. Read the highlighted source passage, not only the generated summary.
3. Check whether the passage actually supports the sentence.
4. If the answer combines multiple sources, ask which source supports each part.
5. If a claim has no supporting passage, treat it as unverified and ask NotebookLM to correct it.
6. Prefer the original source over an AI-generated summary when they disagree.

NotebookLM is source-grounded, but it can still misread, omit, or overstate evidence. A citation is a verification path, not a guarantee of correctness.

## 7. Create quizzes and flashcards

1. Open **Studio**.
2. Select **Quiz** or **Flashcards**.
3. Choose a difficulty. Start with medium; use easy for terminology and hard for transfer/application.
4. Customize the prompt, for example:

   > Create a quiz on the selected Writing Task 2 sources. Test understanding and application, not memorization of wording. Include plausible distractors, explain why each answer is correct, and cite the source concept behind it.

5. Generate the study aid and answer every item before checking the explanation.
6. For every incorrect answer, return to the cited source and write down the misconception.
7. Regenerate a focused set for weak concepts rather than repeating the entire Pack.

You may also ask Chat to create a quiz in text when Studio quiz generation is unavailable on your account.

## 8. Use Studio outputs

Choose the output that serves the learning goal:

| Studio output | IELTS study use |
|---|---|
| Study Guide / Report | Turn a Pack into a structured revision plan, topic summary, or FAQ. |
| Mind Map | See relationships between task requirements, strategies, and common errors. |
| Flashcards | Practise definitions, decision rules, and error recognition through retrieval. |
| Quiz | Test understanding and application, then inspect explanations. |
| Audio Overview | Listen to a discussion of concepts while revising; verify details against text. |
| Video Overview / Slides | Create a visual recap of a strategy or learning sequence. |
| Infographic | Summarize a process or checklist for quick review. |
| Data Table | Compare strategies, error types, or revision priorities. |

Before generating an artifact, select the relevant sources and use the customization prompt to specify the task, learner level, language, and desired structure. After generation:

1. Open the artifact and inspect its contents.
2. Verify important claims and examples against the source citations.
3. Correct misleading simplifications in Chat.
4. Save useful outputs as Notes when that option is available.
5. Remember that editing an exported Google Doc or Sheet does not necessarily update the original Notebook or its source.

Generated Studio artifacts are study aids, not authoritative replacements for the Pack sources.

## 9. Save your own learning notes

1. Use **Save to note** for a useful Chat response, or create a Note in the Sources panel.
2. Add your own summary, mistakes, questions, and next practice task.
3. Keep personal essays and progress notes private. Do not upload them to the public GitHub repository.
4. Select or deselect Note sources just like other sources when asking questions.
5. Export a note only if you need a separate copy; changes to an exported file do not sync back automatically.

## 10. Update when a new Pack version is released

1. Return to the catalog and read the new version's changelog.
2. Download and extract the new Pack ZIP.
3. In the existing Notebook, remove the old Pack sources that are being replaced, then add the new source files. Alternatively, create a fresh Notebook named with the new version if you want to preserve the old study history.
4. Do not leave old and new copies of the same source selected together; that can produce conflicting answers.
5. Re-run a short source-map and citation check.
6. Recreate quizzes or Studio artifacts that depend on changed sources. Existing Studio outputs do not automatically change when a source is updated.

The optional Drive sync integration is not required for this workflow. Manual download and import is the baseline.

## 11. Important limitations

- NotebookLM features, quotas, and mobile support vary by Google account, plan, region, and product version.
- Use desktop web for the complete workflow; some mobile features may be missing or limited.
- NotebookLM may generate inaccurate explanations, quizzes, summaries, or Studio artifacts. Verify them against source passages.
- The Pack is an independent learning aid, not an official IELTS product, an examiner, or a score predictor.
- Speaking transcript feedback does not assess pronunciation or audio unless you separately use an appropriate audio-capable workflow.
- Listening sources in this Edition may be text-based; do not assume they provide audio playback or listening-test simulation.
- Do not upload material you do not have permission to use. Do not upload another person's private work without permission.

## Official NotebookLM help

- [Create a notebook](https://support.google.com/gemininotebook/answer/16206563)
- [Add or discover sources](https://support.google.com/gemininotebook/answer/16215270)
- [Use Chat and citations](https://support.google.com/gemininotebook/answer/16179559)
- [Generate Flashcards or Quizzes](https://support.google.com/gemininotebook/answer/16958963)
- [Create and use Notes](https://support.google.com/gemininotebook/answer/16262519)

Google may change interface labels or supported features. Recheck the official help pages if a control described here has moved.
