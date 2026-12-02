# Agent lifecycle hooks

Hooks are ordered gates around routing and skill execution. A hook contract is
not automatically an executable hook: this repository currently defines the
portable normative lifecycle. CI enforces only deterministic checks explicitly
implemented in workflows/scripts. Do not claim chat-level hooks execute in
GitHub Actions.

| Hook | Runs when | Checks | Default on failure |
|---|---|---|---|
| `before_route` | before selecting skills | trigger, exclusions, task type, source completion | abstain / ask clarification |
| `before_execute` | before reading or transforming input | source available, permission boundary, untrusted-input isolation, tool scope | deny |
| `after_segment` | after source mapping | all received chunks accounted for; uncertain spans marked | hold finalization |
| `after_extract` | after knowledge generation | required fields, atomicity, evidence labels, source refs, coverage | return to extraction |
| `after_enrich` | after examples/exercises | originality, appropriateness, rubric, no unsupported claim | remove or revise asset |
| `before_reuse` | before retrieval/study/feedback | relevant evidence exists; source claim vs general advice separated | disclose evidence gap |
| `before_publish` | before any public artifact | content review AND rights/publication approval, leakage scan, authorized release | deny |
| `after_execute` | after response | completion, confidence, gaps, no private source leakage | correct report |
| `before_skill_change` | before skill authoring | issue, ownership boundary, eval-first plan, version impact | do not implement |
| `after_skill_change` | after skill change | package, lock, routing, eval, composition, tests, docs | do not declare complete |

## Hook payload contract

A hook event should contain only the minimum metadata required:
- `event`: stable hook name;
- `skill_id` and `skill_version`;
- `run_id`: ephemeral, non-sensitive identifier;
- `source_ref`: private conversation source ID where appropriate; never raw body;
- `input_state`: complete / partial / unavailable;
- `policy_result`: allow / deny / abstain / needs-human;
- `checks`: named check outcomes;
- `timestamp`: if available from the host.

Do not put transcript text, excerpts, personal data, secrets, or private review
notes in hook telemetry.

## Implemented versus normative

- Skill and eval JSON structure, skill lock consistency, and repository metadata
  are checked by repository validation and CI.
- The user-supplied transcript completion marker, conversation privacy, and
  human review decisions are agent/user workflow contracts, not server-side
  hooks.
- No current CI hook can observe a private ChatGPT conversation or prove that
  every semantic detail was extracted.
- Future executable hooks must be implemented as explicit code, tested with
  positive/negative/bypass cases, and documented with their actual runtime.
