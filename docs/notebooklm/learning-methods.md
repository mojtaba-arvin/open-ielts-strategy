# NotebookLM Learning Methods and Operating Guide

- Status: Maintained product guidance.
- Issue: #592.
- Documentation baseline: 2026-12-21.
- Audience: learners using the public NotebookLM Learning Edition.

## 1. What NotebookLM is — and is not

NotebookLM is a source-grounded research and learning workspace. A user creates a Notebook, adds selected sources, asks questions in Chat, inspects source citations, and may create study artifacts in Studio.

It is not a general web search engine, a guaranteed fact checker, an independent IELTS examiner, or an automatically personalized long-term tutor. The quality of its answers depends on source quality, source selection, question framing, and the learner's verification.

A Notebook is a bounded working set. Do not assume one Notebook can transparently query another Notebook or that a response can use material that has not been added or selected.

The governing rule for this Edition is:

**Use NotebookLM to interrogate a curated source set; use the original sources to verify important claims; use active practice to test whether the learner can apply the knowledge.**

## 2. Understand the source model before studying

### Source types and practical behavior

NotebookLM supports a changing set of source types. Official documentation currently describes formats and integrations including Google Docs, Slides and Sheets, PDF, DOCX, PPTX, CSV, TXT, Markdown, ePub, images, audio, web URLs, and public YouTube videos with captions. Exact availability can differ by platform, account type, and rollout.

Important behavior to explain to users:

- A web URL import should not be treated as a full website crawl. It generally imports accessible page text, not every linked page, image, script, or embedded resource.
- A YouTube source depends on available captions/transcript. A video without usable captions may not provide the expected textual evidence.
- Drive-backed sources may be refreshed from their Google Drive originals. Confirm the current sync behavior and account eligibility in official Help before relying on it.
- A manually uploaded file is a snapshot. Replacing a file in GitHub does not update a copy already imported into a Notebook.
- A NotebookLM source citation points back to the imported source passage. It does not prove that the source itself is authoritative or legally reusable.
- Studio artifacts are separate generated outputs. Editing a source does not mean an existing Audio Overview, Video Overview, slide deck, infographic, or other Studio artifact has been regenerated.

### Source limits and budgeting

NotebookLM limits vary by account tier and can change. The Help Center and account UI are authoritative. At the documentation baseline, Google's guidance describes a per-source size ceiling of up to 500,000 words or 200 MB, and source-count quotas that vary by plan. Do not hard-code a plan limit into a Pack without a dated recheck.

Edition design targets are deliberately lower than platform maxima:
- Aim for focused source units, not giant course dumps.
- Keep each source short enough to be retrieved and understood independently.
- Keep a Pack's recommended default import set comfortably below the user's current source quota.
- Reserve capacity for learner notes and personal material.
- Split a Pack into task-oriented subpacks if its complete source inventory would crowd out personal sources.
- Display the Pack's source count, total size, word count, and recommended import sets before download.

A target of roughly 1,000–4,000 words per instructional source is an editorial starting point, not a NotebookLM platform limit. Adjust it using real import and citation tests.

## 3. Design Notebook boundaries around learning tasks

Do not create one enormous Notebook for the entire IELTS course by default. Separate Notebooks by skill or by a coherent learning objective.

Recommended starting layout:
- Writing: task analysis, idea development, paragraph coherence, lexical precision, grammar accuracy, revision.
- Speaking: response development, coherence, vocabulary/grammar feedback, transcript review, practice.
- Reading: question-type strategies, evidence location, passage comprehension, timing, error diagnosis.
- Listening: prediction, attention, note-taking, text-supported error review; preserve modality limitations.
- Vocabulary: semantic precision, collocations, context, word families, retrieval and review.
- Study Planning: diagnostic results supplied by the learner, prioritization, weekly planning, revision and reflection.

Use one Notebook per Pack initially. Create a separate Notebook for a specific task or weak area when it reduces irrelevant context. Keep shared glossary or study-planning content separate unless the learner intentionally imports it.

Notebook names should communicate scope and version, for example:
- IELTS Writing — Core Strategies — Pack 1.0.0
- IELTS Reading — Evidence and Question Types — Pack 1.0.0

Do not mix old and new copies of the same source. When replacing a manually uploaded Pack, remove or clearly deselect the obsolete source copies where NotebookLM permits, then import the new version. If the interface does not support safe replacement, create a fresh Notebook for the new Pack and keep the old one as an archive.

## 4. The recommended study cycle

The Edition teaches a repeatable learning loop rather than passive summarization.

### Phase A — Orient

1. Read the Pack's START HERE source.
2. Ask NotebookLM for a hierarchical learning map using the selected sources.
3. Identify prerequisites, core ideas, supporting details, and dependencies.
4. Ask it to flag contradictions, gaps, ambiguous terms, and unsupported claims.
5. Inspect citations for the most important nodes before accepting the map.

Do not ask for a generic summary as the only first step. A summary can hide gaps and dependencies.

### Phase B — Learn one concept

1. Select only the sources relevant to one concept.
2. Use the Learning Guide or a tutor-style Chat instruction when available.
3. Ask for a plain-language explanation, then a more precise explanation.
4. Request a worked example and a counterexample.
5. Ask what conditions make the strategy useful and when it may fail.
6. Open citations and verify the underlying source passage.

Keep the learning objective small enough to test in one short exercise.

### Phase C — Retrieve from memory

1. Close or avoid looking at the source.
2. Explain the concept in the learner's own words.
3. Answer one application question without hints.
4. Only then request feedback and the supporting citation.
5. Repeat with a different example, not merely the same wording.

This is more informative than repeatedly reading summaries because it tests whether the learner can retrieve and apply the idea.

### Phase D — Diagnose errors

Classify errors before choosing the next exercise:
- knowledge gap: the learner does not know the concept;
- reasoning error: the learner knows facts but connects them incorrectly;
- task interpretation error: the learner solves the wrong problem;
- execution error: the learner understands the strategy but applies it inconsistently;
- language/formulation error: the intended idea is present but expression is unclear;
- careless error: an isolated lapse not yet evidence of a stable weakness.

Do not infer a persistent weakness from one ambiguous answer. Ask a second diagnostic question when the evidence is uncertain.

### Phase E — Review and retain

1. Generate a short set of flashcards or a quiz focused on the concepts just learned.
2. Review missed items and request explanations.
3. Save only useful Notes.
4. Label personal interpretation separately from facts stated by the source.
5. Schedule a later retrieval session using the learner's own calendar or study planner.

NotebookLM may offer progress tracking in interactive study tools, but the public Pack does not store or receive a learner's private progress.

## 5. Source selection and citation discipline

For focused work, select only sources relevant to the question. This reduces unrelated context and makes it easier to audit the answer.

Use citations as a verification interface:
- Open citations for key definitions, rules, comparisons, and corrections.
- Check whether the cited passage actually supports the statement.
- Distinguish direct source claims from NotebookLM's synthesis.
- Ask for evidence when a claim has no citation.
- If two sources disagree, ask NotebookLM to show each source's position separately before requesting a comparison.
- If the sources do not answer a question, require an explicit statement that the answer is not established by the current sources.

Do not use citation presence as a substitute for source quality. A weak source can be cited accurately and still be wrong.

## 6. High-value Chat techniques

### A. Source map before summary
Ask for hierarchy, prerequisites, dependencies, and gaps before a summary.

### B. Socratic tutoring
Ask one question at a time. Let the learner attempt an answer before revealing the explanation. Feedback should cite the source and end with a new application question.

### C. Contrastive learning
Compare two similar concepts, strategies, or examples. Require explicit conditions, failure modes, and source evidence.

### D. Worked-example fading
Start with a fully explained example, then a partially completed example, then an independent task. Do not jump immediately to an unsupported score.

### E. Error taxonomy
Ask the system to identify the exact answer segment, classify the error, explain its cause, cite the source, and create a different-context follow-up question.

### F. Evidence audit
Ask which claims are directly supported, inferred, contradicted, or absent from the selected sources.

### G. Retrieval practice
Require a learner attempt before revealing answers. Vary context so the exercise tests transfer rather than memorized wording.

### H. Spaced review
Use missed concepts to create a later review queue. NotebookLM is not assumed to be a complete scheduling system; the learner's calendar or study planner remains the schedule authority.

## 7. Studio: choose the artifact for a specific purpose

Studio features change over time and may vary by account and platform. The following is a learning-method guide, not a promise that every account has every control.

| Studio output | Best learning use | Quality check |
|---|---|---|
| Audio Overview | Orientation, commute review, conversational explanation | Verify names, rules, examples, and claims against sources |
| Video Overview | Visual explanation of a process or conceptual structure | Inspect labels, diagrams, examples, and any factual narration |
| Mind Map | Topic hierarchy, dependencies, concept relationships | Open nodes and check that relationships are source-supported |
| Study Guide | Structured review and key concepts | Check coverage and missing prerequisites |
| Flashcards | Retrieval of definitions, distinctions, and applications | Reject vague, ambiguous, or answer-leaking cards |
| Quiz | Diagnostic and formative assessment | Check distractors, answer key, source support, and coverage |
| Report | A coherent synthesis or study brief | Verify every material claim and caveat |
| Data Table | Structured comparison, taxonomy, or checklist | Check column definitions and source coverage |
| Slide Deck | Presentation or visual review | Check every slide against source passages |
| Infographic | High-level visual summary | Check omissions, labels, proportions, and claims |

Use Studio only after the learner has selected a purpose and relevant sources. A polished artifact is not automatically an accurate artifact. Existing Studio outputs should be treated as stale after material source changes until regenerated and reviewed.

## 8. Mobile and desktop workflow

The mobile app and web experience do not necessarily expose the same features. The official Help Center is the source of truth for current platform availability.

The Edition should provide:
- a mobile quick start for notebook creation, source import, Chat, and supported study tools;
- a desktop guide for advanced source management and features that are unavailable in the app;
- PDF fallback where a particular mobile import flow does not support the canonical Markdown file;
- a clear feature-availability note rather than claiming feature parity.

If a feature is missing in the user's app, do not instruct them to search for a hidden setting. Direct them to the current web/desktop experience when the official documentation identifies it as supported there.

## 9. Privacy and learner control

- Do not upload personal learner essays, speaking transcripts, private chat logs, or progress records into a public repository.
- Learners decide which personal materials to add to their own NotebookLM accounts.
- Never ask users to paste Google tokens, passwords, or private Drive links into public issues.
- Explain that imported sources and generated artifacts are handled under Google's current product and account terms.
- Do not claim that the repository can delete or remotely update copies in a learner's Notebook.
- Encourage users to inspect account data, sharing settings, and source permissions before adding sensitive material.

## 10. Manual NotebookLM acceptance checklist

For every candidate Pack release, a maintainer must test the actual published artifact in NotebookLM and record:
- Pack ID and version;
- date and time zone;
- NotebookLM web or mobile surface;
- account tier/eligibility class, without personal account identifiers;
- source filenames and count;
- import errors or warnings;
- source-map prompt and result;
- at least three source-grounded questions with citation checks;
- one source-comparison task;
- one retrieval quiz/flashcard task;
- one selected Studio artifact and factual review;
- known limitations and pass/fail decision.

Do not include learner-private material. A synthetic fixture Notebook is sufficient for acceptance. Mark the Pack NotebookLM-verified only when this evidence exists.

## 11. Official documentation to recheck

- NotebookLM Help Center: https://support.google.com/notebooklm/
- Add or discover sources and source types: https://support.google.com/notebooklm/answer/16215270
- Audio Overviews: https://support.google.com/notebooklm/answer/16212820
- Video Overviews: https://support.google.com/notebooklm/answer/16212821
- Mind Maps: https://support.google.com/notebooklm/answer/16212283
- Gemini Notebook API overview: https://ai.google.dev/gemini-api/docs/notebooklm
- Gemini Notebook API roadmap: https://ai.google.dev/gemini-api/docs/notebooklm/roadmap

Recheck plan limits, rollout labels, mobile support, and API operations before every public documentation update. Do not turn a dated observation into a permanent product guarantee.
