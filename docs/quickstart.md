# Quick start: build and use a Skill in ChatGPT

This is the supported first-use path for the current product. You do not need to clone the repository, install Python, configure a model, run a CLI, create a database, or deploy a service.

## 1. Bring your own learning material

Start a ChatGPT conversation and provide one or more of:

- Notes you wrote yourself.
- Your own explanations, strategies, or class notes.
- Material you have permission to process for this purpose.
- A learner-authored draft you want to practice or receive feedback on.

Do not upload or reproduce official IELTS test content, answer keys, paid course material, or third-party text unless you have the necessary rights. Keep private learner records in the conversation rather than this public repository.

## 2. Ask ChatGPT to author a Skill

Copy this prompt and attach or paste your material:

> Create or update an IELTS learning Skill from the material I supplied. Preserve my meaning and terminology. Separate facts supported by my material from your own suggestions. Do not invent IELTS rules, band scores, or examiner claims. Show me the complete proposed Skill and list any assumptions or questions before treating it as approved.

For a new Skill, use [the repository Skill template](../templates/SKILL.template.md) as the structure. For an existing Skill, provide its current file and ask ChatGPT to propose a focused revision rather than silently replacing established behavior.

## 3. Review the Skill

Check that it:

- Represents your source material faithfully.
- Explains when to use the method and when not to use it.
- Gives clear, actionable steps rather than generic encouragement.
- Separates source-backed guidance from model-generated suggestions.
- Avoids unsupported band-score guarantees, official-exam claims, and fabricated examples.
- Protects private information and respects content rights.

Ask ChatGPT to revise any part you do not accept. Do not save an unreviewed draft as an approved Skill.

## 4. Practice before accepting the revision

Give ChatGPT a learner-authored response or ask it to create an original practice prompt. Ask it to use the proposed Skill explicitly. Review whether the actual feedback follows the Skill, is understandable, and helps you decide what to improve next.

Give concrete feedback, for example:

> The feedback was too general. Identify the two highest-impact issues, quote only from my own draft, explain why each matters, and give me one focused revision task. Do not rewrite the whole response unless I ask.

Repeat the practice and revision cycle. Keep the approved version and a short change note.

## 5. Save and reuse

Save the approved Skill in the matching `skills/<skill-name>/SKILL.md` path through a reviewed GitHub change. Keep evaluation cases focused on observable behavior and synthetic examples.

A file in GitHub is not automatically installed in ChatGPT and is not automatically loaded in a new conversation. To reuse it, attach or paste the approved Skill file in that conversation, or use a ChatGPT feature that explicitly supports adding Skills. Do not assume a repository URL alone activates it.

## First Skill

Start with [IELTS Writing Feedback](../skills/ielts-writing-feedback/SKILL.md). It is designed to give structured feedback on learner-authored Writing Task 1 and Task 2 drafts. It is not an official band predictor and has not been shown by synthetic tests to improve scores.

For a complete fictional example of the first practice and feedback loop, see the [sample Writing session](sample-writing-session.md). To compare behavior consistently or run a private learner-led practice session without publishing learner work, follow the [Writing Skill validation protocol](evaluation/writing-skill-validation.md). Use the [Speaking, Reading, and Listening validation protocol](evaluation/speaking-reading-listening-validation.md) for the other modules. These protocols are workflows, not evaluation results or evidence of score improvement.

## Optional legacy engineering

The repository still contains a local knowledge library, CLI, extraction, retrieval, Knowledge Pack, MCP, and deployment implementation. These are retained for historical/research continuity, not required for this workflow. See [folder disposition](folder-disposition.md) before using any legacy path. The old CLI-specific guide is explicitly marked as legacy: [product CLI](product-cli.md).
