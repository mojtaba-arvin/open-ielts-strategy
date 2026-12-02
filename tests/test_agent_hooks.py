import unittest

from open_ielts_strategy.agent_hooks import HookBlocked, HookDispatcher, HookEvent, HookOutcome


class AgentHookTests(unittest.TestCase):
    def test_incomplete_source_abstains_or_denies(self):
        dispatcher = HookDispatcher()
        safe = {"input_available": True, "permissions_valid": True, "prompt_injection_isolated": True, "requires_complete_source": True}
        missing = dispatcher.dispatch(HookEvent("before_execute", safe))
        incomplete = dispatcher.dispatch(HookEvent("before_execute", {**safe, "source_complete": False}))
        self.assertEqual(missing.decision, "abstain")
        self.assertEqual(incomplete.decision, "deny")

    def test_execution_requires_prompt_injection_isolation(self):
        dispatcher = HookDispatcher()
        report = dispatcher.dispatch(HookEvent("before_execute", {
            "input_available": True, "permissions_valid": True,
            "prompt_injection_isolated": False,
        }))
        self.assertEqual(report.decision, "deny")

    def test_extract_gate_requires_schema_provenance_coverage_and_atomicity(self):
        dispatcher = HookDispatcher()
        report = dispatcher.dispatch(HookEvent("after_extract", {
            "schema_valid": True, "provenance_valid": True, "coverage_reported": True,
            "atomicity_reviewed": False,
        }))
        self.assertEqual(report.decision, "deny")
        self.assertEqual(report.outcomes[0].code, "extraction_quality_gate_failed")

    def test_publication_is_default_deny(self):
        dispatcher = HookDispatcher()
        report = dispatcher.dispatch(HookEvent("before_publish", {
            "human_content_approved": True, "rights_approved": False,
            "leakage_scan_passed": True,
        }))
        self.assertEqual(report.decision, "deny")

    def test_private_persistence_requires_explicit_safe_state(self):
        dispatcher = HookDispatcher()
        missing = dispatcher.dispatch(HookEvent("after_execute", {}))
        leaked = dispatcher.dispatch(HookEvent("after_execute", {"private_payload_persisted": True}))
        safe = dispatcher.dispatch(HookEvent("after_execute", {"private_payload_persisted": False}))
        self.assertEqual(missing.decision, "abstain")
        self.assertEqual(leaked.decision, "deny")
        self.assertEqual(safe.decision, "allow")

    def test_sensitive_payload_keys_are_rejected(self):
        with self.assertRaisesRegex(ValueError, "sensitive field"):
            HookEvent("before_execute", {"transcript_text": "private"})

    def test_unknown_event_metadata_is_rejected(self):
        with self.assertRaisesRegex(ValueError, "unsupported metadata fact"):
            HookEvent("before_execute", {"notes": "private text"})

    def test_hooks_run_in_priority_order_and_deny_dominates(self):
        dispatcher = HookDispatcher()
        observed = []
        dispatcher.register("before_reuse", "later", lambda event: (observed.append("later") or HookOutcome("later", "allow", "ok")), 20)
        dispatcher.register("before_reuse", "earlier", lambda event: (observed.append("earlier") or HookOutcome("earlier", "deny", "blocked")), 10)
        report = dispatcher.dispatch(HookEvent("before_reuse", {"evidence_available": True}))
        self.assertEqual(observed, ["earlier", "later"])
        self.assertEqual(report.decision, "deny")

    def test_hook_exception_fails_closed(self):
        dispatcher = HookDispatcher()
        def fail(_event):
            raise RuntimeError("private detail must not leak")
        dispatcher.register("before_reuse", "broken", fail)
        report = dispatcher.dispatch(HookEvent("before_reuse", {"evidence_available": True}))
        self.assertEqual(report.decision, "deny")
        self.assertEqual(report.outcomes[-1].code, "hook_execution_error")

    def test_require_raises_when_gate_does_not_allow(self):
        dispatcher = HookDispatcher()
        with self.assertRaises(HookBlocked):
            dispatcher.require(HookEvent("before_route", {"route_confident": False}))

    def test_require_returns_report_when_gate_allows(self):
        report = HookDispatcher().require(HookEvent("before_route", {"route_confident": True}))
        self.assertTrue(report.allowed)

    def test_unconfident_route_abstains(self):
        report = HookDispatcher().dispatch(HookEvent("before_route", {"route_confident": False}))
        self.assertEqual(report.decision, "abstain")


if __name__ == "__main__":
    unittest.main()
