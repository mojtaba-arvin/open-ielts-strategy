"""Convenience facade that wires intake, schema checks, and policy gates."""
from __future__ import annotations

from pathlib import Path
from typing import Any, Iterable

from open_ielts_strategy.agent_hooks import HookBlocked, HookDispatcher, HookEvent, HookReport
from open_ielts_strategy.agent_intake import TranscriptIntake
from open_ielts_strategy.knowledge_index import validate_private_items


class ExtractionBlocked(HookBlocked):
    def __init__(self, errors: list[str], report: HookReport) -> None:
        self.errors = tuple(errors)
        super().__init__(report)


class AgentLifecycle:
    def __init__(self, dispatcher: HookDispatcher | None = None) -> None:
        self.dispatcher = dispatcher or HookDispatcher()

    def before_execute(self, *, input_available: bool, permissions_valid: bool,
                       prompt_injection_isolated: bool, requires_complete_source: bool = False,
                       source_complete: bool | None = None) -> HookReport:
        facts: dict[str, Any] = {
            "input_available": input_available,
            "permissions_valid": permissions_valid,
            "prompt_injection_isolated": prompt_injection_isolated,
            "requires_complete_source": requires_complete_source,
        }
        if source_complete is not None:
            facts["source_complete"] = source_complete
        return self.dispatcher.require(HookEvent("before_execute", facts))

    def after_segment(self, intake: TranscriptIntake) -> HookReport:
        return self.dispatcher.require(intake.completion_event())

    def after_extract(self, items: Iterable[dict[str, Any]], schema_path: str | Path,
                      *, provenance_valid: bool, coverage_reported: bool,
                      atomicity_reviewed: bool) -> tuple[list[str], HookReport]:
        records = list(items)
        errors = validate_private_items(records, schema_path)
        facts = {
            "schema_valid": not errors,
            "provenance_valid": provenance_valid,
            "coverage_reported": coverage_reported,
            "atomicity_reviewed": atomicity_reviewed,
            "item_count": len(records),
        }
        report = self.dispatcher.dispatch(HookEvent("after_extract", facts))
        if not report.allowed:
            if errors:
                raise ExtractionBlocked(errors, report)
            from open_ielts_strategy.agent_hooks import HookBlocked
            raise HookBlocked(report)
        return errors, report

    def after_enrich(self, *, originality_checked: bool, assets_supported: bool,
                     asset_count: int = 0) -> HookReport:
        return self.dispatcher.require(HookEvent("after_enrich", {
            "originality_checked": originality_checked,
            "assets_supported": assets_supported,
            "asset_count": asset_count,
        }))

    def before_reuse(self, *, evidence_available: bool,
                     matching_evidence_count: int = 0) -> HookReport:
        return self.dispatcher.require(HookEvent("before_reuse", {
            "evidence_available": evidence_available,
            "matching_evidence_count": matching_evidence_count,
        }))

    def before_publish(self, *, human_content_approved: bool, rights_approved: bool,
                       leakage_scan_passed: bool) -> HookReport:
        return self.dispatcher.require(HookEvent("before_publish", {
            "human_content_approved": human_content_approved,
            "rights_approved": rights_approved,
            "leakage_scan_passed": leakage_scan_passed,
        }))

    def after_execute(self, *, private_payload_persisted: bool) -> HookReport:
        return self.dispatcher.require(HookEvent("after_execute", {
            "private_payload_persisted": private_payload_persisted,
        }))

    def before_skill_change(self, *, issue_exists: bool, evals_defined_first: bool,
                            semver_assessed: bool, skill_id: str,
                            previous_version: str, next_version: str) -> HookReport:
        return self.dispatcher.require(HookEvent("before_skill_change", {
            "issue_exists": issue_exists, "evals_defined_first": evals_defined_first,
            "semver_assessed": semver_assessed, "skill_id": skill_id,
            "previous_version": previous_version, "next_version": next_version,
        }))

    def after_skill_change(self, *, validators_passed: bool, evals_passed: bool,
                           lock_consistent: bool, skill_id: str, version: str) -> HookReport:
        return self.dispatcher.require(HookEvent("after_skill_change", {
            "validators_passed": validators_passed, "evals_passed": evals_passed,
            "lock_consistent": lock_consistent, "skill_id": skill_id, "version": version,
        }))
