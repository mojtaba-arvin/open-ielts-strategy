# Documentation map

This is the single navigation entry point for repository documentation. It separates the learner journey from maintainer engineering, governance, evaluation, and retained legacy references.

## Start here: learner journey
1. [Quick start](quickstart.md) — begin using the Chat-first IELTS Skill Workshop.
2. [Chat-first Skill workflow](chat-first-skill-workflow.md) — author, review, practise, revise, and approve a Skill.
3. [Sample Writing session](sample-writing-session.md) — a complete synthetic example.
4. [Product roadmap](roadmap.md) — current direction, evidence, and remaining acceptance gates.

Additional learner references: [Practice context](learner/practice-context.md) · [Strategy playbooks](learner/strategy-playbooks.md).

## Skills: normative source of truth
| Capability | Authoritative Skill |
|---|---|
| Writing feedback | [IELTS Writing Feedback](../skills/ielts-writing-feedback/SKILL.md) |
| Speaking transcript feedback | [IELTS Speaking Transcript Feedback](../skills/ielts-speaking-transcript-feedback/SKILL.md) |
| Reading strategy | [IELTS Reading Strategy](../skills/ielts-reading-strategy/SKILL.md) |
| Listening strategy | [IELTS Listening Strategy](../skills/ielts-listening-strategy/SKILL.md) |
| Pronunciation practice | [IELTS Pronunciation Practice](../skills/ielts-pronunciation-practice/SKILL.md) |
| Study planning | [IELTS Study Planning](../skills/ielts-study-planning/SKILL.md) |
| Create or revise Skills | [Skill-authoring Skill](../skills/ielts-skill-authoring/SKILL.md) |
| Curate permitted learning material | [Knowledge-curator Skill](../skills/ielts-knowledge-curator/SKILL.md) |

Skill files define normative behavior. Evaluations live beside their Skills. Documentation explains workflows and contracts; it must not become a competing instruction source.

## Knowledge curation and provenance
- [Curation index](curation/README.md) — topic-organized guidance and historical batch records.
- [Agent-assisted curation workflow](curation/agent-assisted-curation.md).
- [Source-review ledger](curation/source-review-ledger.json) — opaque identifiers and traceability only.

Curation records are provenance/audit notes, not learner instructions or a processing manifest. Never publish private source names, paths, transcripts, or unapproved material.

## Evaluation and quality
Start with [Evaluation framework](evaluation/README.md). Core protocols:
- [Writing Skill validation](evaluation/writing-skill-validation.md).
- [Speaking, Reading, and Listening validation](evaluation/speaking-reading-listening-validation.md).
- [Pronunciation Practice validation](evaluation/pronunciation-practice-validation.md).
- [Independent validation protocol](evaluation/independent-validation-protocol.md) · [Practice human review](evaluation/practice-human-review.md).
- Retained diagnostics: [Knowledge evaluation](evaluation/knowledge-evaluation.md) · [Retrieval quality](evaluation/retrieval-quality-evaluation.md) · [Calibration](evaluation/calibration.md) · [Calibration audit](evaluation/calibration-audit.md) · [LLM judge](evaluation/llm-judge.md) · [Rule-based judge](evaluation/rule-based-judge.md) · [Skill lift](evaluation/skill-lift.md).

Synthetic tests establish repository behavior only. They do not prove learner benefit, IELTS score gains, examiner agreement, or publication rights.

## Agent system and architecture
- [Agent System overview](agent-system/README.md) · [Adding Skills](agent-system/adding-skills.md) · [Evaluation strategy](agent-system/eval-strategy.md).
- [Skill lifecycle](agent-system/lifecycle.md) · [Runtime contract](agent-system/runtime.md) · [Hooks](agent-system/hooks.md).
- [Composition](agent-system/composition.md) · [Versioning](agent-system/versioning.md) · [Orchestration](agent-system/orchestration.md).
- [Architecture decisions and contracts](architecture/) · [Component ownership](architecture/component-ownership.md) · [Skill customization](architecture/skill-customization.md).

## Governance, security, and contribution
- [Governance overview](governance/README.md) · [Branch naming](governance/branch-naming.md).
- [Commit message policy](governance/commit-message-policy.md) · [Commit message audit](governance/commit-message-audit.md) · [Evidence-gated PR merge](governance/evidence-gated-pr-merge.md).
- [Security](governance/security.md) · [Legal and content policy](governance/legal-policy.md) · [CI cost controls](governance/ci-cost-controls.md) · [Continuation decisions](governance/continuation-decisions.md).

## Release and acceptance
- [Release process](release/README.md) · [Knowledge Pack release procedure](release/knowledge-pack-release.md).
- [External acceptance evidence](acceptance/issue-109-external-acceptance-evidence.md).
- [NotebookLM Learning Edition](notebooklm/README.md) — product, architecture, rights, source authoring, publishing, sync, and acceptance.
- [NotebookLM learner guide](notebooklm/learner-guide.md) — exact steps to import a Pack and use it for IELTS study.\n- [NotebookLM learner guide](notebooklm/learner-guide.md) — exact steps to import a Pack and use it for IELTS study.
- [Deployment references](deployment/) · [Production readiness](deployment/production-readiness.md) · [Published MCP HTTP](deployment/published-mcp-http.md).

## Knowledge engineering and retained implementation
- [Knowledge engineering overview](knowledge/README.md) — ingestion, source handling, retrieval, semantic extraction, backups, and private transcript boundaries.
- [Retained legacy implementation references](legacy/README.md) — local CLI, UI, practice answers, and private MCP. These are not prerequisites for the current learner workflow.

## Navigation rules
1. Keep this page as the single documentation navigation entry point.
2. Keep normative learner behavior in `skills/*/SKILL.md`; keep behavioral evaluations beside each Skill.
3. Keep curation history in `curation/`; do not turn curation records into a second instruction library.
4. Put policy in one canonical governance or policy document and link to it.
5. Label optional and legacy engineering references accurately; do not route first-time learners through them.
6. Every new document needs a clear audience, purpose, lifecycle status, and entry in the appropriate index.
7. Update inbound links and domain indexes in the same change when a document moves.
8. Consult [Folder disposition](folder-disposition.md) before deleting or archiving retained material.
