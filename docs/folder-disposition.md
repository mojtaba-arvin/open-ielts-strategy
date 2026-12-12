# Repository folder disposition

> Navigation: see the [documentation map](README.md) for the canonical, audience-oriented index. This document remains the source of truth for active versus retained repository areas.

This document defines which parts of the repository support the current Chat-first Skill Workshop and which are retained legacy engineering. “Legacy” means not part of the default learner journey; it does not mean safe to delete without further work.

## Active product surface

| Path | Status | Decision |
|---|---|---|
| `skills/` | Active | Keep. These are the reusable product artifacts. Keep each Skill's scope and limitations accurate. |
| `templates/` | Active | Keep. Used to author Skills and define synthetic behavioral cases. |
| `docs/quickstart.md`, `docs/chat-first-skill-workflow.md`, `docs/roadmap.md` | Active | Keep. These define the current learner journey and product direction. |
| `docs/README.md` | Active | Keep as the single documentation navigation entry point. |
| `docs/curation/` | Maintainer history | Keep as a topic-organized index of historical curation records. Not learner instructions and not a substitute for Skills. |
| `docs/folder-disposition.md` | Active | Keep current. Source of truth for repository cleanup decisions. |
| `ABOUT.md`, `README.md` | Active | Keep. Public project positioning and navigation. |
| `LICENSE`, `LICENSE-CONTENT`, `NOTICE` | Active governance | Keep. Software and editorial-content terms must remain distinct. |
| `.github/`, `AGENTS.md`, `CONTRIBUTING.md`, commit policy files | Active governance | Keep. Protect contribution, CI, and repository integrity. |

## Retained legacy implementation

| Path | Status | Decision |
|---|---|---|
| `open_ielts_strategy/` | Legacy runtime | Retain unchanged for now. It contains the earlier local knowledge, extraction, retrieval, publishing, evaluation, and MCP implementation. Not required by the Chat-first workflow. |
| `schemas/` | Legacy contracts | Retain while legacy code, tests, and data formats reference them. Re-audit before removal. |
| `registry/` | Legacy governance/data | Retain. The source registry is frozen; do not modify it as part of this pivot. |
| `data/` | Legacy evaluation data | Retain while referenced by calibration/evaluation tooling. Synthetic data is not educational validation. |
| `scripts/` | Legacy tooling plus repository governance | Retain. Some scripts enforce current Git/CI policies; do not remove the folder wholesale. |
| `tests/` | Mixed active/legacy tests | Retain. Existing tests protect repository contracts. Split or retire legacy tests only with a dependency audit and explicit decision. |
| `docs/agent-system/`, `docs/architecture/`, `docs/knowledge/` | Retained technical reference | Keep organized by technical domain; not learner onboarding. |
| `docs/acceptance/`, `docs/evaluation/`, `docs/governance/`, `docs/release/` | Retained evidence and policy | Keep where they govern present tooling or repository policy. Reconcile stale statements when those systems change. |
| Root-level optional engineering guides | Retained reference | Keep paths stable for now; use `docs/README.md` to route them. Move only with a complete inbound-link and dependency audit. |
| `docs/deployment/`, `deploy/`, `Dockerfile.published-mcp`, `compose.published-mcp.yml` | Legacy deployment | Retain. No external service or production deployment is part of the current product. |
| `skills/private-transcript-learning/`, `skills/ielts-knowledge-curator/` | Legacy/maintainer Skills | Retain pending usage and reference audit. Do not make them prerequisites for learners. |

## Cleanup candidates — not deleted in this pivot

1. **Legacy local platform runtime:** after proving no active user-facing or governance dependency, consider moving it to a clearly named archive or a separate repository. Do not delete it now.
2. **Legacy deployment assets:** remove only after confirming no workflow, documentation, release process, or user relies on them.
3. **Private transcript-learning and knowledge-curator Skills:** audit references and intended audience; archive if they are no longer maintained.
4. **Historical technical documentation:** consolidate only after checking links from code, tests, workflows, issues, and contributor instructions.
5. **Overlapping scripts and tests:** do not infer redundancy from names. Use import/reference and workflow dependency evidence before removal.

## Non-negotiable retention constraints

- Do not change `registry/sources.json` in this pivot.
- Do not add official IELTS material, answer keys, transcripts/audio, paid course content, or unlicensed third-party text.
- Do not commit private learner material, local SQLite data, chat logs, or personal progress.
- Do not remove tests or workflows simply to make CI green.
- Do not claim educational effectiveness from synthetic fixtures or successful CI.

## Removal gate

A future deletion or archive PR must list exact paths, show repository-wide references and workflow dependencies, explain migration/redirects where relevant, run the affected tests, and preserve useful history. Directory deletion is not authorized by this disposition document itself.
