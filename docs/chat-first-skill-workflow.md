# Chat-first Skill workflow

## Purpose

Use this repository as durable version control for reusable learning Skills. ChatGPT is the working environment for receiving material, drafting instructions, running practice, and incorporating learner feedback. GitHub stores the reviewed Skill artifact and its history.

## Conversation protocol

### 1. Intake

The learner provides material they authored or are permitted to use. It may arrive in several messages. Until the learner says the material is complete, acknowledge each part and do not prematurely finalize the Skill.

Ask only for essential missing context: intended learner, target task, desired teaching style, or constraints. Do not require a separate extraction/review CLI.

### 2. Author the Skill

Produce a proposed SKILL.md with:
- name and concise activation description;
- purpose, intended learner, and non-goals;
- required inputs and missing-input behavior;
- repeatable teaching/practice procedure;
- feedback and output format;
- examples grounded in supplied material;
- safety, privacy, and content-rights boundaries;
- known limitations;
- version and change notes.

Separate three things explicitly:
1. **Learner-supplied source material** — what the user actually provided.
2. **Assistant-authored instructional suggestions** — useful additions that are not claimed to come from the source.
3. **Open questions** — ambiguous or conflicting points that need the learner's decision.

Do not invent source attribution, rights permission, learner history, or educational validation.

### 3. Review in the conversation

Show the complete proposed Skill or the meaningful diff. The learner can approve, reject, or revise it conversationally. This is the product's human review loop; it is not a separate database workflow.

### 4. Practice

Run at least one realistic exercise using the proposed Skill. Explain the feedback with reference to the Skill's rules. Ask for learner feedback about usefulness, clarity, difficulty, and correctness.

### 5. Revise and version

Update the Skill based on feedback. Record a concise changelog entry describing what changed and why. Keep synthetic evaluation cases separate from private learner submissions.

### 6. Reuse later

When starting a new conversation, make the desired Skill available by attaching/pasting its file or using a ChatGPT capability that explicitly supports Skills. State the version being used. Do not assume GitHub files automatically load into ChatGPT or persist as hidden instructions.

## Repository boundaries

- Never commit private essays, personal transcripts, chat logs, or learner progress records.
- Never add official IELTS questions, answer keys, audio/transcripts, paid course content, or unlicensed third-party text.
- The source registry remains frozen unless a separately justified, rights-reviewed change is approved.
- A learner's approval of a Skill means it matches their intended workflow; it does not certify IELTS accuracy or educational effectiveness.
- Synthetic evaluation fixtures establish only the behaviors they actually test.
- Do not claim official band scoring, examiner equivalence, pronunciation assessment, or learner score improvement without the corresponding capability and independent evidence.

## Practical first session

Start from [IELTS Writing Feedback](../skills/ielts-writing-feedback/SKILL.md). Ask the learner to provide their own Writing notes or explain their preferred method. Tailor the Skill using that content, then practice with a learner-authored response or an original synthetic exercise. Do not commit the learner's response.
