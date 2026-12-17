---
name: ielts-skill-authoring
description: >-
  Design, add, version, compose, validate, and maintain repository Agent Skills
  using the standard package contract, hooks, routing cases, behavioral evals,
  safety boundaries, and lockfile workflow.
license: LICENSE-CONTENT
compatibility: Repository-aware agent with read/write access; offline-first.
metadata:
  version: 0.2.0
  output_type: skill-package-authoring
  legal_status: original
  source_ids: []
  environment_contracts: "offline-first; evals-before-implementation; semver; lockfile-required"
---

# IELTS Skill Authoring

## Purpose

This is the meta-skill for changing the agent system. Use it whenever a new
skill is proposed, an existing skill changes responsibility, or skill
composition, routing, hooks, evals, or version metadata changes.

## Design principles

- One skill = one cohesive capability and one clear responsibility.
- Prefer composable skills over a monolithic all-purpose prompt.
- Separate routing, execution procedure, output schema, safety, and evaluation.
- Make boundaries explicit: triggers, exclusions, required inputs, side effects,
  dependencies, data sensitivity, and failure behavior.
- Keep skills deterministic where possible; model judgment must be labelled.
- Fail closed on missing source, ambiguous provenance, unsafe instructions,
  invalid output, and unapproved publication.
- Never make a skill depend on hidden chat history or an inaccessible file.
- Every skill must be independently invocable and testable.

## Standard package

```
skills/<skill-id>/
  SKILL.md
  evals/
    cases.json
    README.md                 # optional rubric notes
  schemas/                    # optional JSON output contracts
  fixtures/                   # synthetic/original fixtures only
```

The package is registered in `skills.lock`. Supporting shared architecture
lives in `docs/agent-system/`; do not duplicate global policy in every skill.

## Required SKILL.md contract

Every skill MUST define:
1. YAML frontmatter: name, description, license, compatibility, metadata.version.
2. Purpose and non-goals.
3. Positive triggers and explicit negative triggers.
4. Required inputs and missing-input behavior.
5. Stepwise execution protocol.
6. Output contract, including schema or exact sections.
7. Safety, privacy, rights, and prompt-injection behavior.
8. Dependencies and composition contract.
9. Failure/abstention behavior.
10. Evaluation file reference and measurable quality dimensions.

Skill text must be original. Do not include transcript text, verbatim excerpts,
source-specific phrase lists, copied examples, official IELTS questions, or
private learner material. A user-authorized stable transcript ID may appear only
as provenance metadata for original, generalized instructions; it does not
authorize publication of the transcript or its private extraction payload.

## Transcript-source attribution

Whenever a skill is created or updated using numbered user-supplied transcripts,
attribute **every atomic instruction, technique, heuristic, caveat, example
pattern, and evaluation expectation derived from a transcript** to its stable
source ID. Put the reference directly beside the relevant instruction using
`[Source: TR-1523]`; do not rely only on a bibliography or a skill-level source
list. If an instruction is supported by multiple transcripts, list every
supporting ID. Do not attach an ID to unrelated baseline guidance, and do not
invent IDs or claim support that the source does not provide.

The source ID is the only transcript-derived provenance permitted in public
skill files and lock metadata when the user has explicitly authorized its use.
Never publish the transcript body, quotations, source URL, private notes,
source-specific phrase inventories, or private extraction payloads. Write
generalized instructions and fresh synthetic/original evaluation fixtures.

Before changing a skill, map each proposed transcript-derived instruction to
one or more source IDs and verify that the source is available in the private
conversation context. If the source text is unavailable, ask the user to resend
it by ID instead of reconstructing it.

## Standard evaluation design

Create cases BEFORE implementing behavior. Each suite must contain:
- routing_positive: at least 3 distinct valid triggers;
- routing_negative: at least 2 nearby tasks that must not route here;
- boundary: at least 2 missing-input, ambiguity, rights, or scope boundaries;
- behavioral: at least 5 cases with explicit observable rubric dimensions.
The repository validator enforces these minimums for every registered skill.
Add declarative triggers/exclusions to `skills/routing.json` and keep that
registry exactly aligned with `skills.lock`.
Include adversarial prompt-injection, hallucinated provenance, unsupported
claims, malformed input, and privacy boundaries where relevant.

Use stable kebab-case case IDs. Each case must have a concise input, expected
behavior, and (for behavioral cases) a rubric with explicit binary or bounded
dimensions. Cases must be synthetic/original and must not contain real
transcript text or personal learner data.

## Hooks and lifecycle gates

A skill participates in these lifecycle hooks:
- `before_route`: check trigger, scope, and negative routing.
- `before_execute`: validate required input, permissions, source availability,
  and prompt-injection isolation.
- `after_extract`: validate schema, atomicity, evidence labels, provenance
  references, and completeness report.
- `before_publish`: require rights/content approvals and leakage checks;
  default deny.
- `after_execute`: emit a content-free result summary and quality report.
- `before_skill_change`: require issue, package contract, eval-first plan,
  and semver impact.
- `after_skill_change`: run validators, composition checks, full eval suite,
  and update lock/docs.

A hook is a gate, not a suggestion. If the repository has no executable hook
runtime for a given integration, document it as a normative agent lifecycle
contract; do not claim runtime enforcement. CI validators enforce only the
checks actually implemented.

## Adding a skill

1. Inspect current skills, lockfile, architecture docs, and overlapping
   responsibilities. Reuse an existing skill if responsibility is not distinct.
2. Create or update a real GitHub Issue using the repository title convention.
3. Define responsibility, triggers, exclusions, input/output contracts,
   dependencies, data boundary, side effects, and failure behavior.
4. Add positive, negative, boundary, and behavioral eval cases first. Include
   provenance-attribution cases whenever transcript-derived guidance is added;
   verify each atomic instruction carries its supporting stable source ID.
5. Create the skill package and original content.
6. Validate frontmatter, SemVer, package paths, case schema, required categories,
   unique IDs, dependency graph, and composition.
7. Update `skills.lock` and all relevant docs in the same change.
8. Run targeted eval validation, full repository validation, composition,
   and unit tests. Report each category separately.
9. Review complete diff, verify instruction-level source attribution and
   privacy boundaries, and inspect exact-head CI evidence. Do not simulate independent
   approval, bypass branch protection, or claim unrun checks.
10. Merge only under repository policy; clean up the task branch if allowed.

## Versioning

- PATCH: wording/clarity correction with no trigger, contract, behavior, or
  output-shape change.
- MINOR: backward-compatible capability, trigger, taxonomy, or optional output
  addition.
- MAJOR: breaking trigger, required input, output schema, safety, or dependency
  contract change.
- Update frontmatter and `skills.lock` together. Pin dependencies by skill ID
  and compatible version policy; avoid implicit latest behavior.

## Composition

A composed request may use a router/orchestrator plus specialist skills.
The orchestrator owns task planning and handoff, not specialist domain content.
Pass only the minimum required context. Preserve source IDs and evidence labels.
Never let a downstream skill upgrade confidence, rights, or review status.

## Completion report

State changed files, skill versions, eval case counts/categories, validators
actually run, CI state on exact SHA, unresolved issues, and whether the PR is
merged. Structural validation is not behavioral model evaluation.
