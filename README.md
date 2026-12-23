# Open IELTS Strategy — Chat-first Skill Workshop

Build, personalize, practice, and improve reusable IELTS learning Skills through an ordinary ChatGPT conversation.

This project is now **chat-first**. You bring learning notes or material you are allowed to use; ChatGPT helps turn them into a reusable Skill, you review the instructions, practice with the Skill, and refine it from observed behavior. GitHub keeps approved Skill files and their version history.

**No local installation, Python environment, database, CLI, retrieval service, or MCP server is required for the primary workflow.**

## Start in one conversation

1. Open ChatGPT and provide your own notes, explanations, or permitted material.
2. Ask ChatGPT to create or update a focused IELTS Skill from that material.
3. Review the proposed Skill and correct misunderstandings or unwanted teaching choices.
4. Ask it to run a real practice exercise using the proposed Skill.
5. Give feedback on the explanation, correction, and exercise; request a revision.
6. Save the approved version in this repository. For a later chat, provide that Skill file again or use a ChatGPT feature that explicitly supports adding Skills.

A GitHub file is **not automatically installed or loaded** into ChatGPT conversations. Reuse requires making the Skill available to the conversation.

## First ready-to-use Skill

- [IELTS Writing Feedback](skills/ielts-writing-feedback/SKILL.md) — feedback on learner-authored Task 1 and Task 2 drafts.
- [Chat-first workflow](docs/chat-first-skill-workflow.md)
- [Skill template](templates/SKILL.template.md)
- [Evaluation-case template](templates/skill-evaluation.template.json)
- [Writing Skill validation protocol](docs/evaluation/writing-skill-validation.md) — synthetic comparison and privacy-safe practice
- [Speaking, Reading, and Listening validation protocol](docs/evaluation/speaking-reading-listening-validation.md) — module-specific synthetic checks and private practice
- [Sample Writing practice session](docs/sample-writing-session.md) — a fully synthetic end-to-end example

The Writing Skill is a starting point, not a personalized course or evidence of improved IELTS scores.

## Product boundaries

- Use only material you authored or are permitted to process. Do not add official IELTS questions, answer keys, audio, transcripts, paid preparation content, or unlicensed third-party material.
- Keep private essays, transcripts, chat logs, and personal progress records out of this public repository.
- A citation, URL, or rights label is not itself permission to republish.
- Synthetic tests check Skill structure, routing, and defined behavior. They do not prove learning gains, official band accuracy, or examiner agreement.
- Speaking feedback is text/transcript-based; it does not assess pronunciation or audio. Listening functionality must be understood within its documented text-only limits.

## Documentation guide

Start with the [documentation map](docs/README.md) for a role-based guide to learner, contributor, maintainer, evaluation, governance, and retained legacy documentation.

## Repository map

- `skills/`: reusable IELTS Skills and their behavioral test cases.
- `templates/`: starting points for new Skills and evaluation cases.
- `docs/chat-first-skill-workflow.md`: practical author/review/practice/revision process.
- `docs/folder-disposition.md`: what is active, legacy, retained, or a future cleanup candidate.
- `docs/quickstart.md`: primary no-install quick start.
- `docs/roadmap.md`: current product direction and evidence gates.
- `ABOUT.md`: concise project overview and intended use.

The previous Knowledge Pack, local-library, retrieval, CLI, MCP, and deployment implementation is retained as legacy engineering for now. It is not part of the default user journey; see [folder disposition](docs/folder-disposition.md). Do not treat legacy commands or deployment files as the recommended way to start.

## Licensing

The MIT license covers all original project-authored software and content, including Skills, documentation, and educational materials. Third-party materials remain subject to their owners' licenses; see [LICENSE-CONTENT](LICENSE-CONTENT) and [NOTICE](NOTICE).