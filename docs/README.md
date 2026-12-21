# Documentation map

This is the single navigation entry point for repository documentation. The current learner workflow is deliberately separate from maintainer engineering references and retained legacy implementation notes.

## Learner path

| Audience / need | Canonical document | Status |
|---|---|---|
| First-time user | [Quick start](quickstart.md) | Current |
| Author, review, practise, revise | [Chat-first Skill workflow](chat-first-skill-workflow.md) | Current |
| See a complete synthetic example | [Sample Writing session](sample-writing-session.md) | Current |
| Understand product direction | [Roadmap](roadmap.md) | Current |
| Study with NotebookLM | [NotebookLM Learning Edition](notebooklm/README.md) | Planned; no public Pack released |

The supported product path is: start with the quick start, use or author a Skill from permitted material, review it, practise with original or learner-authored content, then save an approved revision. The legacy local platform, Knowledge Pack, retrieval, CLI, MCP, and deployment components are not prerequisites.

## Skills: source of truth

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

Skill files define normative behavior. Evaluation cases live beside each Skill in its `evals/` directory. Documentation may explain workflows and contracts, but must not duplicate Skill instructions as a second source of truth.

## Evaluation and quality

| Topic | Documents |
|---|---|
| Evaluation overview | [Evaluation](evaluation.md) · [Knowledge evaluation](knowledge-evaluation.md) |
| Evaluation design and review | [Evaluation strategy](agent-system/eval-strategy.md) · [Independent validation protocol](evaluation/independent-validation-protocol.md) · [Practice human review](evaluation/practice-human-review.md) |
| Writing behavior | [Writing Skill validation](writing-skill-validation.md) |
| Speaking, Reading, Listening behavior | [Speaking, Reading, and Listening validation](speaking-reading-listening-validation.md) |
| Pronunciation behavior | [Pronunciation Practice validation](pronunciation-practice-validation.md) |
| Retained platform evaluation | [Retrieval quality](retrieval-quality-evaluation.md) · [Calibration](calibration.md) · [Calibration audit](calibration-audit.md) · [LLM judge](llm-judge.md) · [Rule-based judge](rule-based-judge.md) |

Synthetic evaluations verify observable Skill behavior and repository contracts. They do not establish learning gains, official band accuracy, examiner agreement, or legal permission.

## Maintainer documentation

### NotebookLM Learning Edition

- [NotebookLM product and technical architecture](notebooklm/architecture.md)
- [ADR-002: NotebookLM Learning Edition](architecture/adr-002-notebooklm-learning-edition.md)

### Skill system and authoring

- [Agent System overview](agent-system/README.md)
- [Adding Skills](agent-system/adding-skills.md)
- [Knowledge taxonomy](agent-system/knowledge-taxonomy.md)
- [Skill lifecycle](agent-system/lifecycle.md)
- [Runtime contract](agent-system/runtime.md)
- [Hooks](agent-system/hooks.md)
- [Composition](composition.md)
- [Skill lift](skill-lift.md)
- [Versioning](versioning.md)

### Governance, security, and contribution

- [Governance overview](governance.md)
- [Branch naming](governance/branch-naming.md)
- [Commit message policy](governance/commit-message-policy.md)
- [Commit message audit](governance/commit-message-audit.md)
- [Evidence-gated PR merge](governance/evidence-gated-pr-merge.md)
- [Security](security.md)
- [Legal and content policy](legal-policy.md)
- [CI cost controls](ci-cost-controls.md)

### Release and acceptance

- [Release process](release.md)
- [Knowledge Pack release procedure](release/knowledge-pack-release.md)
- [External acceptance evidence](acceptance/issue-109-external-acceptance-evidence.md)
- [Continuation decisions](continuation-decisions.md)

## Knowledge engineering reference

These documents describe optional or retained knowledge-engineering workflows. They are maintainer references, not learner onboarding.

- [Curation record index](curation/README.md) — historical, partial records organized by topic.
- [Agent-assisted curation workflow](agent-knowledge-curation.md)
- [Knowledge ingestion](knowledge-ingestion.md) · [Source ingestion](source-ingestion.md) · [Semantic extraction](semantic-extraction.md)
- [Knowledge reference](knowledge/) · [Backup and recovery](knowledge-backup-recovery.md) · [Published Knowledge Pack](knowledge/published-knowledge-pack-v1.md)
- [Private transcript extraction](private-transcript-extraction.md) · [Private transcript audit](private-transcript-audit.md)
- [Knowledge evaluation](knowledge-evaluation.md)

## Retained legacy engineering reference

The following areas remain for maintenance and historical continuity. They are not part of the supported first-use path.

| Area | Reference |
|---|---|
| Architecture and contracts | [Architecture decisions](architecture/) · [Component ownership](architecture/component-ownership.md) · [Skill customization](architecture/skill-customization.md) |
| Retrieval and orchestration | [Hybrid retrieval](hybrid-retrieval.md) · [Semantic routing](semantic-routing.md) · [Orchestration](orchestration.md) |
| Local application and interfaces | [Product CLI](product-cli.md) · [Local UI and documents](local-ui-and-documents.md) · [Local practice answers](local-practice-answers.md) · [Practice context](practice-context.md) |
| Audio and MCP | [Audio processing](audio-processing.md) · [Private Knowledge MCP](private-knowledge-mcp.md) |
| Deployment | [Deployment guides](deployment/) · [Production readiness](deployment/production-readiness.md) · [Published MCP HTTP](deployment/published-mcp-http.md) |

Consult [Folder disposition](folder-disposition.md) before changing or removing retained components. “Legacy” means not in the default learner journey; it does not mean safe to delete without a dependency audit.

## Navigation rules

1. Keep this page as the single documentation navigation entry point.
2. Keep normative learner behavior in `skills/*/SKILL.md`; keep behavioral evaluations beside their Skill.
3. Keep historical curation records in `docs/curation/`, grouped and named by subject. They are provenance/audit notes, not a second instruction library.
4. Put policy in one relevant governance or policy document and link to it rather than duplicating it.
5. Label optional or legacy engineering references accurately; do not route first-time users through them.
6. Preserve paths for existing documents unless a move includes inbound-link updates and link validation.
7. Every new document must have a clear audience, purpose, status, and entry in the appropriate index.
