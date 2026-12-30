# Repository folder disposition

> Navigation: [Documentation map](README.md). This document is the source of truth for active versus retained repository areas and documentation placement.

“Legacy” means not part of the default learner journey. It does not mean safe to delete without a dependency, workflow, and user-impact audit.

## Documentation layout
| Path | Audience / status | Decision |
|---|---|---|
| `docs/README.md` | All audiences | Single canonical documentation index. |
| `docs/quickstart.md`, `docs/chat-first-skill-workflow.md`, `docs/sample-writing-session.md`, `docs/roadmap.md` | Learners and contributors | Deliberate top-level entry points; keep in `docs/` root. |
| `docs/folder-disposition.md` | Maintainers | Keep in `docs/` root as the documentation and repository retention policy. |
| `docs/branch-naming-policy.md` | Contributors / maintainers | Bootstrap-managed portable branch-policy reference; retain at its manifest-owned path. The target's own `AGENTS.md`, governance documents, and executable validator remain authoritative. |
| `docs/curation/` | Maintainers | Topic-organized historical curation, batch records, and opaque provenance ledger. |
| `docs/evaluation/` | Maintainers / reviewers | Structural, behavioral, human-review, and retained platform evaluation protocols. |
| `docs/governance/` | Contributors / maintainers | Repository governance, security, legal/content policy, CI, and lifecycle decisions. |
| `docs/agent-system/`, `docs/architecture/` | Agent and platform maintainers | Skill system, runtime, orchestration, architecture, and design contracts. |
| `docs/knowledge/` | Knowledge-system maintainers | Ingestion, retrieval, provenance, backup, and private transcript boundaries. |
| `docs/learner/` | Learners / authors | Optional practice context and strategy playbooks; not normative Skill instructions. |
| `docs/notebooklm/` | NotebookLM maintainers and users | Product contract, source authoring, rights, publication, sync, and acceptance. |
| `docs/release/`, `docs/acceptance/` | Release maintainers | Release process, immutable artifact procedures, and external acceptance evidence. |
| `docs/deployment/` | Deployment maintainers | Retained deployment and runtime operations references. |
| `docs/legacy/` | Maintainers | Retained local CLI/UI/MCP and practice implementation references; not part of the supported first-use path. |

Only the six deliberate entry-point files and the explicitly Bootstrap-managed `branch-naming-policy.md` above belong directly in `docs/`. New repository-owned topic documents must be placed in the owning domain directory, not added to the root.

## Active product surface
| Path | Status | Decision |
|---|---|---|
| `skills/` | Active | Keep. These are the reusable product artifacts and normative behavior. |
| `templates/` | Active | Keep. Used to author Skills and define synthetic behavioral cases. |
| `ABOUT.md`, `README.md` | Active | Keep. Public project positioning and navigation. |
| `LICENSE`, `LICENSE-CONTENT`, `NOTICE` | Active governance | Keep. Software and editorial-content terms remain distinct. |
| `.github/`, `AGENTS.md`, `CONTRIBUTING.md`, commit policy files | Active governance | Keep. Protect contribution, CI, and repository integrity. |

## Retained legacy implementation
| Path | Status | Decision |
|---|---|---|
| `open_ielts_strategy/` | Legacy runtime | Retain unchanged for now. It contains the earlier local knowledge, extraction, retrieval, publishing, evaluation, and MCP implementation. |
| `schemas/` | Legacy contracts | Retain while code, tests, and data formats reference them. Re-audit before removal. |
| `registry/` | Legacy governance/data | Retain. The source registry is frozen; do not modify it as part of this documentation reorganization. |
| `data/` | Legacy evaluation data | Retain while referenced by calibration/evaluation tooling. Synthetic data is not educational validation. |
| `scripts/` | Mixed legacy tooling and active repository governance | Retain. Some scripts enforce current Git/CI policies; do not remove the folder wholesale. |
| `tests/` | Mixed active/legacy tests | Retain. Split or retire tests only with a dependency audit and explicit decision. |
| `docs/legacy/` | Retained documentation | Keep grouped and clearly labelled; do not treat it as supported learner onboarding. |

## Cleanup candidates — not deleted by documentation reorganization
1. Legacy local platform runtime: consider archive/separation only after proving no active user-facing or governance dependency.
2. Legacy deployment assets: remove only after checking workflows, docs, releases, and user reliance.
3. Private transcript-learning and knowledge-curator Skills: audit references and intended audience before any archive decision.
4. Historical technical documents: consolidate only after checking code, tests, workflows, issues, and contributor instructions.
5. Overlapping scripts and tests: never infer redundancy from names.

## Non-negotiable retention constraints
- Do not change `registry/sources.json` in this pivot.
- Do not add official IELTS material, answer keys, transcripts/audio, paid course content, or unlicensed third-party text.
- Do not commit private learner material, local SQLite data, chat logs, or personal progress.
- Do not remove tests or workflows simply to make CI green.
- Do not claim educational effectiveness from synthetic fixtures or successful CI.

## Removal gate
A future deletion or archive PR must list exact paths, show repository-wide references and workflow dependencies, explain migrations/redirects where relevant, run affected tests, and preserve useful history. This document authorizes organization, not deletion of retained content.
