# Open IELTS Strategy — Chat-first Skill Workshop

This repository is a home for building, improving, versioning, and practicing reusable IELTS learning Skills with ChatGPT.

The primary workflow is conversational. You provide your own learning notes or material you are permitted to use in chat. The assistant turns that material into a focused Skill, tests it through practice, revises it from your feedback, and stores the durable Skill files and change history here.

**You do not need to install Python, run a CLI, configure a database, or operate an MCP server to use this workflow.**

## Start here

1. Open a conversation with ChatGPT.
2. Provide your own notes, explanations, or material you have permission to process. You can send it in multiple messages.
3. Ask: **"Create or update an IELTS Skill from this material. Preserve my meaning, distinguish source facts from your suggestions, and show me the proposed Skill."**
4. Review the proposed Skill. Correct anything that does not represent your material or teaching preference.
5. Ask ChatGPT to run a real practice exercise using the Skill.
6. Give feedback on the teaching, corrections, and exercise. Ask for a revision.
7. Save the approved Skill version in this repository. On a later chat, provide the Skill file or its contents to ChatGPT and ask it to use that version.

A file stored on GitHub is not automatically installed in ChatGPT or loaded into every new conversation. To reuse a Skill, make its contents available in the conversation (or use a ChatGPT feature that explicitly supports adding Skills).

## First ready-to-use Skill

- [IELTS Writing Feedback](skills/ielts-writing-feedback/SKILL.md): feedback on learner-authored Task 1 and Task 2 drafts.
- [How to build and practice a Skill](docs/chat-first-skill-workflow.md)
- [Reusable Skill template](templates/SKILL.template.md)
- [Skill evaluation template](templates/skill-evaluation.template.json)

The existing Writing Skill is a starting point, not a claim that we have completed a personalized Writing course. Add your own learning material in chat before asking the assistant to tailor its method.

## What belongs in this repository

- Reusable Skill instructions authored for this project.
- Original examples and synthetic evaluation cases.
- Source references and rights/permission metadata where relevant.
- Skill version history and concise change notes.
- Tests that check structure, routing, safety boundaries, and defined behavior.

## What does not belong here

- Private learner essays, personal transcripts, chat logs, or personal progress records.
- Official IELTS test questions, answer keys, audio, transcripts, or paid preparation content.
- Third-party material without permission for the intended use.
- Secrets, API keys, or private source bodies.

Keep learner content in the conversation unless you explicitly decide it is safe and appropriate to publish. A source attribution or rights label is not itself legal permission.

## Evaluation and honest claims

Structural checks and synthetic fixtures can detect regressions in Skill files. They do not prove that a Skill improves IELTS scores, predicts official bands, matches examiner judgments, or improves learner outcomes. Those claims require appropriate independent educational validation.

For Speaking, the current feedback Skill is text/transcript-based and does not assess pronunciation or audio. Listening capabilities must likewise be described according to their actual text-only boundaries.

## Existing engineering

This repository previously developed a larger Knowledge Pack, local knowledge library, retrieval, CLI, MCP, and deployment architecture. That work and its history are intentionally preserved during this product pivot; those components are not prerequisites for the chat-first workflow. Do not expand or remove the legacy runtime merely to make the new workflow work. Any later cleanup should be a separate, evidence-based change.

## Content and licensing

The MIT license covers project software only. Skill/editorial content may have separate terms; see [LICENSE-CONTENT](LICENSE-CONTENT) and [NOTICE](NOTICE). Respect third-party rights and the repository's frozen source registry. Do not add official IELTS or unlicensed third-party test content.

## Contributing

Use issue-linked branches and the repository's commit/PR policies. For a new Skill, start with the template and evaluation contract, keep examples original or synthetic, and update the Skill's version and change notes when its behavior changes.
