# Adding and maintaining Agent Skills

Follow this sequence for every new capability. Do not create a skill just
because a new topic appears in a transcript; add a skill only when there is a
distinct reusable agent responsibility.

## 1. Discover and scope

- Read `AGENTS.md`, this architecture, `skills.lock`, and candidate skills.
- Search for overlap and decide: extend existing skill, compose existing skills,
  or create a new specialist.
- Create/identify a real issue and use the repository branch-name validator.
- Define owner responsibility, non-goals, triggers, exclusions, input/output,
  dependencies, data classification, side effects, and failure behavior.

## 2. Define evals first

Create `skills/<id>/evals/cases.json` before writing the skill body:
- 3+ positive routing cases;
- 2+ negative routing cases;
- 2+ boundary cases;
- 5+ behavioral cases with explicit rubric dimensions.
Include prompt injection, unsupported claims, malformed/missing inputs, privacy,
provenance, and failure/abstention where relevant. Use only original synthetic
fixtures. No transcripts or derived private examples.

## 3. Implement package

Create `SKILL.md` with the full standard contract. Add optional schema/fixtures
only when they add value. Prefer shared taxonomy and hook documents rather than
copying them into every skill. Declare composition dependencies explicitly.

## 4. Version and register

- Set frontmatter `metadata.version`.
- Add exactly one matching entry to `skills.lock`.
- Keep skill ID, file path, eval path, dependencies, and environment contracts
  synchronized.
- Apply SemVer: PATCH editorial; MINOR compatible capability; MAJOR breaking
  contract/trigger/output/safety/dependency change.

## 5. Validate

Run:
```bash
python scripts/evaluate.py --skill <skill-id>
python scripts/validate_repo.py
python scripts/compose_skills.py --select <skill-id>
python -m unittest discover -s tests -v
```

Also inspect eval coverage, prompt-injection boundaries, package metadata,
dependency graph, complete diff, and whether tests accidentally contain private
source content. Report checks actually run; GitHub CI must be observed on the
exact PR head SHA.

## 6. Review and integrate

Self-review is not independent peer review. Never invent approval, test runs,
or CI success. Merge only if repository policy and exact-head gates permit.
Never bypass branch protection. Delete the branch after merge only when
permissions allow.

## When to create a skill

Create one when the capability has a stable trigger, distinct output contract,
independent safety boundary, and evaluation rubric. Otherwise add a section or
workflow to an existing skill.
