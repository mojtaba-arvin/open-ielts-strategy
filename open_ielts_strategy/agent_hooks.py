"""Deterministic, fail-closed lifecycle hooks for Agent Skill workflows.

Events contain policy facts only. Never pass transcript bodies, learner text,
private source IDs, secrets, or extracted private payloads to this module.
"""
from __future__ import annotations

from dataclasses import dataclass
import re
from typing import Any, Callable, Mapping

HOOK_NAMES = (
    "before_route", "before_execute", "after_segment", "after_extract",
    "after_enrich", "before_reuse", "before_publish", "after_execute",
    "before_skill_change", "after_skill_change",
)
DECISIONS = {"allow", "deny", "abstain"}
_FORBIDDEN_FACT_KEYS = {
    "source_text", "transcript", "transcript_text", "raw_input", "raw_text",
    "private_payload", "payload", "excerpt", "body", "content", "learner_text",
    "source_id", "private_source_id", "secret", "token", "password",
}
_ALLOWED_FACTS = {
    "before_route": {"route_confident"},
    "before_execute": {"requires_complete_source", "source_complete", "input_available", "permissions_valid", "prompt_injection_isolated"},
    "after_segment": {"source_complete", "all_segments_accounted", "chunk_count", "accounted_count"},
    "after_extract": {"schema_valid", "provenance_valid", "coverage_reported", "atomicity_reviewed", "item_count", "duplicate_count"},
    "after_enrich": {"originality_checked", "assets_supported", "asset_count"},
    "before_reuse": {"evidence_available", "matching_evidence_count"},
    "before_publish": {"human_content_approved", "rights_approved", "leakage_scan_passed"},
    "after_execute": {"private_payload_persisted", "result_status", "output_count"},
    "before_skill_change": {"issue_exists", "evals_defined_first", "semver_assessed", "skill_id", "previous_version", "next_version"},
    "after_skill_change": {"validators_passed", "evals_passed", "lock_consistent", "skill_id", "version"},
}
_TEXT_FACTS = {"skill_id", "previous_version", "next_version", "version", "result_status"}
_SAFE_TOKEN = re.compile(r"^[a-zA-Z0-9._:+-]{1,128}$")


@dataclass(frozen=True)
class HookEvent:
    name: str
    facts: Mapping[str, Any]

    def __post_init__(self) -> None:
        if self.name not in HOOK_NAMES:
            raise ValueError(f"unknown lifecycle hook: {self.name}")
        if not isinstance(self.facts, Mapping):
            raise ValueError("hook facts must be a mapping")
        _reject_sensitive_keys(self.facts)
        allowed = _ALLOWED_FACTS[self.name]
        unknown = set(self.facts) - allowed
        if unknown:
            raise ValueError(f"unsupported metadata fact for {self.name}")
        for key, value in self.facts.items():
            if key in _TEXT_FACTS:
                if not isinstance(value, str) or not _SAFE_TOKEN.fullmatch(value):
                    raise ValueError(f"{key} must be a short non-sensitive token")
            elif type(value) not in (bool, int):
                raise ValueError(f"{key} must be a boolean or integer fact")
            elif isinstance(value, int) and not isinstance(value, bool) and value < 0:
                raise ValueError(f"{key} cannot be negative")


@dataclass(frozen=True)
class HookOutcome:
    hook_id: str
    decision: str
    code: str

    def __post_init__(self) -> None:
        if self.decision not in DECISIONS:
            raise ValueError("invalid hook decision")
        if not self.hook_id or not self.code or not _SAFE_TOKEN.fullmatch(self.hook_id) or not _SAFE_TOKEN.fullmatch(self.code):
            raise ValueError("hook_id and code must be short non-sensitive tokens")


@dataclass(frozen=True)
class HookReport:
    event: str
    decision: str
    outcomes: tuple[HookOutcome, ...]

    @property
    def allowed(self) -> bool:
        return self.decision == "allow"


Hook = Callable[[HookEvent], HookOutcome]


def _reject_sensitive_keys(value: Any, path: str = "facts") -> None:
    if isinstance(value, Mapping):
        for key, child in value.items():
            normalized = str(key).casefold()
            if normalized in _FORBIDDEN_FACT_KEYS:
                raise ValueError(f"{path}: sensitive field is not allowed")
            _reject_sensitive_keys(child, f"{path}.{key}")
    elif isinstance(value, (list, tuple)):
        for index, child in enumerate(value):
            _reject_sensitive_keys(child, f"{path}[{index}]")


def _policy_outcome(event: HookEvent) -> HookOutcome:
    facts = event.facts

    def require_all(keys: tuple[str, ...], code: str) -> HookOutcome:
        missing = [key for key in keys if facts.get(key) is not True]
        if not missing:
            return HookOutcome("builtin-policy", "allow", "policy_satisfied")
        if any(key not in facts for key in missing):
            return HookOutcome("builtin-policy", "abstain", f"{code}_missing")
        return HookOutcome("builtin-policy", "deny", code)

    if event.name == "before_route":
        if "route_confident" not in facts:
            return HookOutcome("builtin-policy", "abstain", "route_confidence_missing")
        if facts.get("route_confident") is not True:
            return HookOutcome("builtin-policy", "abstain", "route_not_confident")
        return HookOutcome("builtin-policy", "allow", "route_confident")
    if event.name == "before_execute":
        preconditions = require_all(
            ("input_available", "permissions_valid", "prompt_injection_isolated"),
            "execution_preconditions_failed",
        )
        if preconditions.decision != "allow":
            return preconditions
        if facts.get("requires_complete_source") is True:
            return require_all(("source_complete",), "source_incomplete")
        return HookOutcome("builtin-policy", "allow", "execution_preconditions_satisfied")
    elif event.name == "after_segment":
        return require_all(("source_complete", "all_segments_accounted"), "segmentation_incomplete")
    elif event.name == "after_extract":
        return require_all(
            ("schema_valid", "provenance_valid", "coverage_reported", "atomicity_reviewed"),
            "extraction_quality_gate_failed",
        )
    elif event.name == "after_enrich":
        return require_all(("originality_checked", "assets_supported"), "enrichment_gate_failed")
    elif event.name == "before_reuse":
        return require_all(("evidence_available",), "evidence_unavailable")
    elif event.name == "before_publish":
        return require_all(
            ("human_content_approved", "rights_approved", "leakage_scan_passed"),
            "publication_not_approved",
        )
    elif event.name == "after_execute":
        if "private_payload_persisted" not in facts:
            return HookOutcome("builtin-policy", "abstain", "private_payload_persistence_state_missing")
        if facts.get("private_payload_persisted") is True:
            return HookOutcome("builtin-policy", "deny", "private_payload_persistence_forbidden")
        return HookOutcome("builtin-policy", "allow", "private_payload_not_persisted")
    elif event.name == "before_skill_change":
        return require_all(("issue_exists", "evals_defined_first", "semver_assessed"), "skill_change_gate_failed")
    elif event.name == "after_skill_change":
        return require_all(("validators_passed", "evals_passed", "lock_consistent"), "skill_change_validation_failed")
    return HookOutcome("builtin-policy", "allow", "no_additional_gate")


class HookBlocked(RuntimeError):
    """Raised when a caller attempts to continue through a denied/abstaining gate."""

    def __init__(self, report: HookReport) -> None:
        self.report = report
        super().__init__(f"lifecycle gate blocked: {report.event}:{report.decision}")


class HookDispatcher:
    """Ordered hook dispatcher; deny dominates abstain, which dominates allow."""

    def __init__(self) -> None:
        self._hooks: dict[str, list[tuple[int, str, Hook]]] = {}

    def register(self, event_name: str, hook_id: str, callback: Hook, priority: int = 100) -> None:
        if event_name not in HOOK_NAMES:
            raise ValueError(f"unknown lifecycle hook: {event_name}")
        if (not isinstance(hook_id, str) or not _SAFE_TOKEN.fullmatch(hook_id)
                or not callable(callback) or type(priority) is not int):
            raise ValueError("hook_id, callback, and integer priority are required")
        hooks = self._hooks.setdefault(event_name, [])
        if any(existing_id == hook_id for _, existing_id, _ in hooks):
            raise ValueError(f"duplicate hook id for {event_name}: {hook_id}")
        hooks.append((priority, hook_id, callback))
        hooks.sort(key=lambda item: (item[0], item[1]))

    def dispatch(self, event: HookEvent) -> HookReport:
        if not isinstance(event, HookEvent):
            raise TypeError("dispatch requires a HookEvent")
        outcomes = [_policy_outcome(event)]
        for _, hook_id, callback in self._hooks.get(event.name, []):
            try:
                result = callback(event)
            except Exception:
                result = HookOutcome(hook_id, "deny", "hook_execution_error")
            if not isinstance(result, HookOutcome):
                result = HookOutcome(hook_id, "deny", "invalid_hook_result")
            elif result.hook_id != hook_id:
                result = HookOutcome(hook_id, "deny", "hook_identity_mismatch")
            outcomes.append(result)
        decisions = {outcome.decision for outcome in outcomes}
        decision = "deny" if "deny" in decisions else "abstain" if "abstain" in decisions else "allow"
        return HookReport(event.name, decision, tuple(outcomes))

    def require(self, event: HookEvent) -> HookReport:
        """Dispatch a gate and raise unless every built-in/custom hook allows it."""
        report = self.dispatch(event)
        if not report.allowed:
            raise HookBlocked(report)
        return report
