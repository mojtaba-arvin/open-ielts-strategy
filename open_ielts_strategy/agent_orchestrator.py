"""Planning-only Agent orchestrator: route, gate, and resolve dependencies."""
from __future__ import annotations

from dataclasses import dataclass
from typing import Any

from open_ielts_strategy.agent_hooks import HookDispatcher, HookEvent, HookReport
from open_ielts_strategy.agent_routing import RouteDecision, route_request


@dataclass(frozen=True)
class AgentPlan:
    status: str
    route: RouteDecision
    gate: HookReport
    skill_order: tuple[str, ...]


def plan_request(
    request: str,
    routing_config: dict[str, Any],
    skill_lock: dict[str, Any],
    dispatcher: HookDispatcher | None = None,
    explicit_skills: list[str] | None = None,
) -> AgentPlan:
    """Return a deterministic execution plan; this function never calls a model."""
    router = dispatcher or HookDispatcher()
    route = route_request(request, routing_config, skill_lock, explicit_skills)
    gate = router.dispatch(HookEvent("before_route", {"route_confident": route.status == "selected"}))
    if route.status != "selected" or not gate.allowed:
        return AgentPlan("abstain", route, gate, ())
    return AgentPlan("planned", route, gate, route.dependency_order)
