# Documentation map

This page is the canonical entry point for documentation. Choose the section that matches your role; do not treat every document in this repository as part of the learner workflow.

## Start here

| Audience | Read | Purpose |
|---|---|---|
| New learner or first-time user | [Quick start](quickstart.md) | Build and use a Skill in ChatGPT without local setup. |
| Learner / Skill user | [Chat-first Skill workflow](chat-first-skill-workflow.md) | Author, review, practise, and revise a Skill. |
| Learner / example reader | [Sample Writing session](sample-writing-session.md) | Synthetic end-to-end example of the workflow. |
| Anyone assessing project scope | [Roadmap](roadmap.md) · [Folder disposition](folder-disposition.md) | Current product direction and what is active versus retained. |

**Supported product path:** start with the quick start, use an existing Skill or author one from permitted material, review it, practise with original or learner-authored content, then save an approved revision. The older local platform, Knowledge Pack, retrieval, CLI, MCP, and deployment components are not prerequisites.

## Active Skills and authoring

| Need | Canonical location |
|---|---|
| Writing feedback | [IELTS Writing Feedback](../skills/ielts-writing-feedback/SKILL.md) |
| Speaking transcript feedback | [IELTS Speaking Transcript Feedback](../skills/ielts-speaking-transcript-feedback/SKILL.md) |
| Reading strategy | [IELTS Reading Strategy](../skills/ielts-reading-strategy/SKILL.md) |
| Listening strategy | [IELTS Listening Strategy](../skills/ielts-listening-strategy/SKILL.md) |
| Pronunciation practice | [IELTS Pronunciation Practice](../skills/ielts-pronunciation-practice/SKILL.md) |
| Study planning | [IELTS Study Planning](../skills/ielts-study-planning/SKILL.md) |
| Create or revise a Skill | [Skill-authoring Skill](../skills/ielts-skill-authoring/SKILL.md) · [Skill template](../templates/SKILL.template.md) |
| Curate permitted learning material | [Knowledge-curator Skill](../skills/ielts-knowledge-curator/SKILL.md) · [Curation workflow](agent-knowledge-curation.md) |

Skill files are the authoritative instructions. Evaluation cases live beside each Skill under its `evals/` directory. Do not copy Skill instructions into documentation as a second source of truth.

## Evaluation and quality

| Topic | Documents |
|---|---|
| Evaluation overview | [Evaluation](evaluation.md) · [Knowledge evaluation](knowledge-evaluation.md) |
| Evaluation design and review | [Evaluation strategy](agent-system/eval-strategy.md) · [Independent validation protocol](evaluation/independent-validation-protocol.md) · [Practice human review](evaluation/practice-human-review.md) |
| Writing behavior | [Writing Skill validation](writing-skill-validation.md) |
| Speaking, Reading, Listening behavior | [Speaking, Reading, and Listening validation](speaking-reading-listening-validation.md) |
| Retrieval and extraction quality (legacy platform) | [Retrieval quality evaluation](retrieval-quality-evaluation.md) · [Calibration](calibration.md) · [Calibration audit](calibration-audit.md) · [LLM judge](llm-judge.md) · [Rule-based judge](rule-based-judge.md) |

Synthetic evaluations verify observable Skill behavior and repository contracts. They do not establish learning gains, official band accuracy, examiner agreement, or legal permission.

## Maintainer guidance

### Skill system

- [Agent System overview](agent-system/README.md)
- [Adding Skills](agent-system/adding-skills.md)
- [Knowledge taxonomy](agent-system/knowledge-taxonomy.md)
- [Skill lifecycle](agent-system/lifecycle.md)
- [Runtime contract](agent-system/runtime.md)
- [Hooks](agent-system/hooks.md)
- [Composition](composition.md)
- [Skill lift](skill-lift.md)
- [Versioning](versioning.md)

### Governance and contribution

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

## Retained legacy engineering reference

The following documents describe earlier or optional platform components. They are retained for maintenance and historical continuity; they are not the supported first-use path.

| Area | Reference |
|---|---|
| Architecture | [Architecture decisions and contracts](architecture/) · [Component ownership](architecture/component-ownership.md) · [Skill customization](architecture/skill-customization.md) |
| Knowledge ingestion and curation | [Knowledge ingestion](knowledge-ingestion.md) · [Source ingestion](source-ingestion.md) · [Semantic extraction](semantic-extraction.md) · [Agent-assisted curation](agent-knowledge-curation.md) |
| Knowledge storage and publication | [Knowledge reference](knowledge/) · [Knowledge backup and recovery](knowledge-backup-recovery.md) · [Published Knowledge Pack](knowledge/published-knowledge-pack-v1.md) |
| Retrieval and orchestration | [Hybrid retrieval](hybrid-retrieval.md) · [Semantic routing](semantic-routing.md) · [Orchestration](orchestration.md) |
| Local application and interfaces | [Product CLI](product-cli.md) · [Local UI and documents](local-ui-and-documents.md) · [Local practice answers](local-practice-answers.md) · [Practice context](practice-context.md) |
| Audio and private processing | [Audio processing](audio-processing.md) · [Private transcript extraction](private-transcript-extraction.md) · [Private transcript audit](private-transcript-audit.md) · [Private Knowledge MCP](private-knowledge-mcp.md) |
| Deployment | [Deployment guides](deployment/) · [Production readiness](deployment/production-readiness.md) · [Published MCP HTTP](deployment/published-mcp-http.md) |

Consult [Folder disposition](folder-disposition.md) before changing or removing legacy components. Legacy code and documentation are retained until their references and operational dependencies have been audited.

## Historical curation records

Files named `knowledge-curation-batch-*.md` are historical, partial records of previously incorporated generalized guidance. They are not learner instructions and do not represent complete coverage of any source collection. Use the current Skill files, their source attribution, and `skills.lock` as the operational record. Never infer collection completion from the number of batch documents.

## Navigation and maintenance rules

1. Keep this index as the single documentation navigation entry point.
2. Keep normative Skill behavior in `skills/*/SKILL.md`; keep synthetic behavioral cases beside the Skill.
3. Put policy in the relevant governance or policy document and link to it rather than duplicating it.
4. Label retained legacy material explicitly and do not link it as the primary learner path.
5. Preserve stable document paths unless a move includes a complete inbound-link update and validation.
6. When adding a document, add it to the appropriate section here and state its audience and status.
