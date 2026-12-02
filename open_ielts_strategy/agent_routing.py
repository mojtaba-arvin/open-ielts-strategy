"""Explainable deterministic routing for the repository's declared Agent Skills."""
from __future__ import annotations

import re
from dataclasses import dataclass
from typing import Any

_TOKEN_RE = re.compile(r"[^\w]+", re.UNICODE)


def normalize_text(value: str) -> str:
    return " ".join(_TOKEN_RE.sub(" ", value.casefold()).split())


def _contains_phrase(normalized_request: str, phrase: str) -> bool:
    normalized_phrase = normalize_text(phrase)
    return bool(normalized_phrase) and f" {normalized_phrase} " in f" {normalized_request} "


@dataclass(frozen=True)
class RouteDecision:
    status: str
    selected: tuple[str, ...]
    reasons: tuple[tuple[str, tuple[str, ...]], ...]
    excluded: tuple[tuple[str, tuple[str, ...]], ...]
    dependency_order: tuple[str, ...] = ()


def route_request(
    request: str,
    routing_config: dict[str, Any],
    skill_lock: dict[str, Any],
    explicit_skills: list[str] | None = None,
) -> RouteDecision:
    """Route by declared phrase triggers; abstain rather than guess.

    This is a deterministic baseline router, not a semantic classifier. Callers
    can supply explicit skill IDs when the user has selected a specialist.
    """
    if not isinstance(request, str) or not request.strip():
        raise ValueError("request must be non-empty text")
    entries = skill_lock.get("skills") if isinstance(skill_lock, dict) else None
    if not isinstance(entries, list):
        raise ValueError("skill lock must contain a skills list")
    manifest = {}
    for index, entry in enumerate(entries):
        if not isinstance(entry, dict):
            raise ValueError(f"skill lock entry {index} must be an object")
        name = entry.get("name")
        if not isinstance(name, str) or not name.strip() or name in manifest:
            raise ValueError(f"skill lock entry {index} has an invalid or duplicate name")
        manifest[name] = entry
    if explicit_skills is not None:
        if (not isinstance(explicit_skills, list) or not explicit_skills
                or any(not isinstance(skill, str) or skill not in manifest for skill in explicit_skills)
                or len(explicit_skills) != len(set(explicit_skills))):
            raise ValueError("explicit skills must name registered skills")
        from open_ielts_strategy.composition import resolve_dependencies
        order = resolve_dependencies(explicit_skills, entries)
        return RouteDecision(
            "selected", tuple(explicit_skills),
            tuple((skill, ("explicit_user_selection",)) for skill in explicit_skills),
            (), tuple(order),
        )

    route_entries = routing_config.get("routes") if isinstance(routing_config, dict) else None
    if not isinstance(route_entries, list):
        raise ValueError("routing config must contain a routes list")
    normalized = normalize_text(request)
    matches: list[tuple[int, int, str, tuple[str, ...], bool]] = []
    excluded: list[tuple[str, tuple[str, ...]]] = []
    seen = set()
    for route in route_entries:
        if not isinstance(route, dict):
            raise ValueError("route entry must be an object")
        skill = route.get("skill")
        if not isinstance(skill, str) or skill not in manifest or skill in seen:
            raise ValueError(f"route references unknown or duplicate skill: {skill}")
        seen.add(skill)
        triggers = route.get("triggers", [])
        exclusions = route.get("exclusions", [])
        if (not isinstance(triggers, list) or not triggers
                or any(not isinstance(item, str) or not item.strip() for item in triggers)
                or not isinstance(exclusions, list)
                or any(not isinstance(item, str) or not item.strip() for item in exclusions)):
            raise ValueError(f"{skill}: triggers and exclusions must be lists of non-empty strings")
        priority = route.get("priority", 100)
        exclusive = route.get("exclusive", False)
        if type(priority) is not int or priority < 0 or type(exclusive) is not bool:
            raise ValueError(f"{skill}: invalid priority or exclusivity metadata")
        blocked = tuple(item for item in exclusions if isinstance(item, str) and _contains_phrase(normalized, item))
        if blocked:
            excluded.append((skill, blocked))
            continue
        found = tuple(item for item in triggers if isinstance(item, str) and _contains_phrase(normalized, item))
        if found:
            matches.append((len(found), priority, skill, found, exclusive))
    if not matches:
        return RouteDecision("abstain", (), (), tuple(excluded), ())
    exclusive = [item for item in matches if item[4]]
    if exclusive:
        matches = exclusive
    matches.sort(key=lambda item: (item[1], -item[0], item[2]))
    selected = tuple(item[2] for item in matches)
    reasons = tuple((item[2], item[3]) for item in matches)
    from open_ielts_strategy.composition import resolve_dependencies
    order = resolve_dependencies(list(selected), entries)
    return RouteDecision("selected", selected, reasons, tuple(excluded), tuple(order))
