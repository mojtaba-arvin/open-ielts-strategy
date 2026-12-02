# Executable Agent System runtime

The runtime is deliberately small, deterministic, offline-first, and model-free.
It supplies enforceable boundaries and a route plan; it does not pretend to run
the LLM or observe private ChatGPT conversation state.

## Modules

- `agent_intake.py`: counts transcript chunks and treats one received message
  as complete by default. Explicitly multi-part input uses `final=False` for
  earlier chunks and `final=True` for the last; text is discarded.
- `agent_hooks.py`: validates lifecycle events, rejects sensitive payload
  fields, runs ordered custom hooks, and applies built-in fail-closed gates.
- `agent_lifecycle.py`: wires transcript intake, private schema validation,
  extraction/enrichment/reuse/publication gates, and skill-change gates.
- `agent_routing.py`: matches declared trigger/exclusion phrases and returns
  explainable skill IDs.
- `agent_orchestrator.py`: combines route selection, the `before_route` gate,
  and dependency resolution into a plan. It never executes a model.
- `agent_evaluation.py`: computes precision/recall/F1 only from a human-
  adjudicated one-to-one mapping between extracted and reference IDs.
- `knowledge_index.py`: validates private records against JSON Schema and
  provides deterministic lexical search with explicit facets.
- `validate_agent_system.py`: checks route registry, eval minimums, and schema
  validity in CI.

## Offline route planning

From a repository checkout:

```bash
python -m pip install --no-deps .
ielts-agent-plan "Extract every useful point from this podcast transcript."
ielts-agent-plan "Give me writing feedback and speaking feedback."
ielts-agent-plan "Tell me a joke"  # abstains with exit status 2
```

This command plans only. It does not call an LLM, open a transcript, access the
network, or persist user text. Explicit skill selection is available with
`--skill <skill-id>`.

## Lifecycle usage

```python
from open_ielts_strategy.agent_hooks import HookDispatcher, HookEvent

dispatcher = HookDispatcher()
decision = dispatcher.dispatch(HookEvent(
    "before_execute",
    {"requires_complete_source": True, "source_complete": False},
))
assert decision.decision == "deny"
```

Use `AgentLifecycle` as the application-facing facade. For a complete
single-message transcript, call `receive_chunk(text)` (the default is
`final=True`), mark the segment with `mark_segment_accounted(number)`, then call
`AgentLifecycle.after_segment(intake)`. For an explicitly multi-part source,
call `receive_chunk(text, final=False)` for earlier parts and
`receive_chunk(text, final=True)` for the last part. Alternatively, a caller
that knows the stream has ended may call `mark_complete()`; no fixed user-facing
phrase is required. The gate still requires every received segment to be
accounted for. The intake object never stores supplied text.

## Built-in gates

| Hook | Required facts | Failure |
|---|---|---|
| before_route | route_confident | abstain |
| before_execute | input_available, permissions_valid, prompt_injection_isolated; source_complete when required | abstain/deny |
| after_segment | source_complete, all_segments_accounted | abstain/deny |
| after_extract | schema_valid, provenance_valid, coverage_reported, atomicity_reviewed | abstain/deny |
| after_enrich | originality_checked, assets_supported | abstain/deny |
| before_reuse | evidence_available | abstain |
| before_publish | human_content_approved, rights_approved, leakage_scan_passed | abstain/deny |
| after_execute | private_payload_persisted=false | abstain/deny |
| before_skill_change | issue_exists, evals_defined_first, semver_assessed | abstain/deny |
| after_skill_change | validators_passed, evals_passed, lock_consistent | abstain/deny |

A missing fact abstains; an explicit failed fact denies. Deny dominates abstain
and allow. Hook callbacks execute in priority order; exceptions and malformed
callback results fail closed. Hook reports contain only stable reason codes,
never user-provided text.

## Routing

`skills/routing.json` is the canonical declarative phrase router. Each skill
must have triggers, exclusions, priority, and exclusivity. The initial router
is intentionally conservative and keyword/phrase based; it abstains when no
declared trigger matches. It supports multi-skill composition for independent
specialist requests. It is not a semantic classifier and must not be marketed
as one.

## Evaluation and quality

- Structural eval validation checks case schema and category minimums.
- Reference-based coverage requires an explicit reference inventory and
  human-adjudicated one-to-one mapping. Without these, status is
  `not_measured` and no precision/recall/F1 is emitted.
- Synthetic fixtures validate wiring and policy contracts only.
- LLM self-judgment is not independent ground truth.
- Learner outcomes require a separately designed, independently reviewed study.

## Knowledge and retrieval

Private knowledge records validate against
`schemas/private-knowledge-item.schema.json`. Learning, practice, study-plan,
and feedback artifacts validate against `schemas/learning-asset.schema.json`.
The lexical index filters by any record facet (e.g. skills, topics,
knowledge_type, learner_levels, evidence_status, review_status) and ranks
matching records deterministically.

These private schemas do not grant publication rights. The public Knowledge
Pack release path and its existing provenance/review gates remain separate.

## Enforcement boundary

The runtime can enforce facts explicitly supplied by its caller. It cannot
prove that a ChatGPT conversation included every transcript chunk, that a
human actually reviewed educational content, or that a permission statement is
legally valid. Those remain external attestations and must not be fabricated.
