# Agent System Architecture

This directory defines the shared operating model for repository Agent Skills,
lifecycle hooks, knowledge extraction, evaluation, and skill authoring.

## Architecture at a glance

```text
User input
  -> Intake / source boundary
  -> Router (before_route)
  -> Orchestrator
      -> Transcript Knowledge Curator
      -> domain specialist skills (Speaking / Writing / Reading / Listening)
      -> verification / exercise / retrieval specialists (as needed)
  -> after_extract schema + coverage + provenance checks
  -> private knowledge inventory
  -> retrieval / study / original practice / feedback
  -> before_publish (default deny; separate human rights + content approvals)
  -> published Knowledge Pack (only when explicitly authorized)
```

The conversation-first path is the fast path: the user supplies text directly,
the curator processes it in the active conversation, and private output stays
in that conversation. A stable transcript ID is a locator only. If the body is
needed again and is unavailable, ask the user to resend it.

## Documents

- [Lifecycle and design patterns](lifecycle.md)
- [Agent hooks and enforcement boundary](hooks.md)
- [Knowledge taxonomy and item contract](knowledge-taxonomy.md)
- [Adding and changing skills](adding-skills.md)
- [Evaluation strategy](eval-strategy.md)
- [Executable runtime and enforcement](runtime.md)

## Core patterns

1. **Intake → classify → atomize → enrich → verify → audit → package.**
2. **Evidence-first:** source assertion, agent inference, and external fact are
   different fields and never silently collapse into one claim.
3. **Atomic knowledge:** one independently retrievable idea per item.
4. **High recall, explicit uncertainty:** capture small points; flag uncertain
   or questionable claims rather than silently dropping them.
5. **Specialist composition:** orchestration delegates; specialists own domain
   logic and their own evals.
6. **Fail-closed publication:** extraction is private and unapproved by default.
7. **Eval-first change:** cases precede implementation; every skill is pinned.
8. **No source body in Git:** no transcript text, excerpts, private item payloads,
   or private source pointers in code, fixtures, issues, PRs, or CI artifacts.

## Status semantics

- **Normative:** a documented agent instruction; depends on agent compliance.
- **Validated:** a deterministic repository validator checked structure.
- **Evaluated:** a defined behavioral suite was run against a model/agent and
  results are available.
- **Human-reviewed:** an actual human decision exists with attributable record.
- **Publication-approved:** separate rights and publication authorization exists.

Never use one status to imply another.


## Retained engineering references

- [Skill composition](composition.md)
- [Orchestration](orchestration.md)
- [Versioning](versioning.md)
