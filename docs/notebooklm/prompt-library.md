# NotebookLM Learning Prompt Library

Use these prompts after importing the relevant Pack sources. Replace bracketed instructions with the learner's task. Select only the relevant sources where the NotebookLM interface allows source selection.

## 1. Build a learning map

Using only the selected sources:
1. Build a hierarchical map of the subject.
2. Identify prerequisite concepts and dependencies.
3. Separate core concepts from supporting details.
4. Identify overlapping, conflicting, ambiguous, or missing information.
5. Propose a beginner-to-advanced learning sequence.
6. Cite source passages for every major concept.
Do not invent missing information. Mark unsupported areas as unknown.

## 2. Teach one concept Socratically

Act as a rigorous tutor using only the selected sources. Teach one concept at a time. First ask one question to check my current understanding. Do not reveal the answer before I attempt it. After my answer, identify what is correct, explain errors, cite the supporting passage, and give one new application question. Increase difficulty gradually.

## 3. Compare two strategies

Compare the strategies in the selected sources. Create a table with purpose, prerequisites, steps, strengths, weaknesses, failure modes, when to use each, and source evidence. Do not assume similar terminology means equivalent methods. Mark unsupported comparisons as unknown.

## 4. Analyze a worked example

Analyze the selected example against the rules in the sources. Identify each decision, explain why it works or fails, cite the relevant source, and show one improved alternative. Separate objective rule violations from optional stylistic preferences. Do not invent a score unless the sources define a valid rubric.

## 5. Diagnose my answer

Analyze my answer using only the selected sources. For each issue:
1. Quote only the minimum phrase needed to identify it.
2. Classify it as a knowledge gap, reasoning error, task interpretation error, execution error, language/formulation issue, or possible careless error.
3. Explain why it matters.
4. Cite the source rule.
5. Give one correction.
6. Create a new question testing the same skill in a different context.
Do not infer a stable weakness from one ambiguous answer.

## 6. Create a diagnostic quiz

Create a diagnostic quiz from the selected sources. Test understanding, application, and reasoning rather than memorization alone. Include plausible distractors and cover essential as well as easily confused concepts. Ask one question at a time and do not reveal the answer before I respond. After each response, explain the answer and cite the source.

## 7. Generate high-quality flashcards

Create concise flashcards from the selected sources. Include definitions, distinctions, conditions, application decisions, and common misconceptions. Avoid cards that depend on vague wording or an answer that is obvious from grammar alone. Keep each card focused on one retrievable idea. Provide source references for the answer.

## 8. Retrieval practice without hints

Quiz me on the selected concepts without showing the source explanation or answer first. Ask one question at a time. Require me to explain the reasoning. After I respond, grade only against criteria explicitly stated in the sources, explain the gap, and ask a transfer question using a new context.

## 9. Evidence audit

Audit the answer or summary below against the selected sources. Classify each material claim as directly supported, reasonably inferred, contradicted, or not established. Cite evidence for supported and contradicted claims. Do not fill gaps with general knowledge. End with the smallest set of unresolved questions.

## 10. Build a spaced-review queue

From my missed questions in this session, identify the underlying concepts that need review. Group related errors, prioritize by importance and uncertainty, and propose a later review sequence. Do not claim to know my long-term retention from this single session. I will manage the actual schedule in my calendar or study planner.

## 11. Prepare an Audio Overview brief

Create an educational Audio Overview brief for the selected sources. Focus on the key concepts, reasoning behind each strategy, common mistakes, short original examples, and questions that encourage the learner to pause and think. Prioritize understanding over entertainment. Do not add unsupported facts. After generation, list claims the learner should verify against the original sources.

## 12. Prepare a Video Overview brief

Prepare a Video Overview plan for the selected sources. Define the learning objective, audience, sequence, visual metaphors, essential labels, examples, and claims that need source citations. Avoid decorative visuals that obscure the logic. Flag concepts that are difficult to represent visually. The generated video must be checked against the source text before use.

## 13. Create a study guide

Create a study guide from the selected sources with learning objectives, prerequisite review, key concepts, step-by-step strategies, common mistakes, worked examples, practice tasks, answer explanations, and a final self-check. Cite each substantive section and mark source gaps.

## 14. Separate facts from recommendations

For each recommendation in the selected sources, identify the supporting rationale, conditions, limitations, and whether it is a universal rule or context-dependent advice. Do not turn a recommendation into a mandatory rule unless the source says so.

## 15. Plan a focused study session

I have [time available] and want to improve [specific task]. Using the selected sources, propose one focused session with a clear objective, short explanation, worked example, independent attempt, feedback step, and retrieval check. Do not invent my current ability or claim a predicted score.

## 16. Verify a Studio artifact

Review this generated artifact against the selected source set. Identify missing key ideas, unsupported statements, factual errors, misleading simplifications, and outdated details. Cite the source for every correction. Do not mark the artifact as accurate merely because it sounds fluent or polished.

## Prompt usage rules

- Select sources before asking a focused question.
- Ask one question at a time when practicing.
- Require the learner to attempt an answer before revealing the explanation.
- Inspect citations rather than accepting fluent answers at face value.
- Ask for explicit uncertainty when sources do not answer the question.
- Use Studio for a defined learning purpose and verify its output.
- Never upload private learner work into the public repository or its CI.
