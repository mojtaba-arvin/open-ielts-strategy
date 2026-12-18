"""Deterministic evaluation primitives; no model calls or network access."""
from dataclasses import dataclass
from math import isfinite
from typing import Iterable, Any

@dataclass(frozen=True)
class CaseResult:
    case_id: str
    passed: bool
    score: float
    notes: str = ""

def resolution_rate(results: Iterable[CaseResult]) -> float:
    items = list(results)
    return sum(item.passed for item in items) / len(items) if items else 0.0

def skill_lift(with_skill: Iterable[CaseResult], without_skill: Iterable[CaseResult]) -> float:
    """Difference in resolution rates, bounded by [-1, 1]."""
    return resolution_rate(with_skill) - resolution_rate(without_skill)

def paired_outcome_summary(with_skill: Iterable[CaseResult], without_skill: Iterable[CaseResult]) -> dict[str, int | float]:
    """Summarize paired case transitions and mean descriptive score delta.

    Case IDs, rather than input ordering, define each pair. This is a fixed-suite
    regression summary, not an estimate of learner benefit or causal effectiveness.
    """
    enabled = list(with_skill)
    baseline = list(without_skill)
    enabled_by_id = {item.case_id: item for item in enabled}
    baseline_by_id = {item.case_id: item for item in baseline}
    if len(enabled_by_id) != len(enabled) or len(baseline_by_id) != len(baseline):
        raise ValueError("paired results must not contain duplicate case IDs")
    if set(enabled_by_id) != set(baseline_by_id):
        raise ValueError("paired results must contain exactly the same case IDs")

    improved = regressed = unchanged = 0
    score_delta_total = 0.0
    for case_id, before in baseline_by_id.items():
        after = enabled_by_id[case_id]
        if after.passed and not before.passed:
            improved += 1
        elif before.passed and not after.passed:
            regressed += 1
        else:
            unchanged += 1
        score_delta_total += after.score - before.score

    count = len(baseline)
    return {
        "improved": improved,
        "regressed": regressed,
        "unchanged": unchanged,
        "mean_score_delta": score_delta_total / count if count else 0.0,
    }


def validate_case(case: Any) -> list[str]:
    """Validate one evaluation case without assuming parsed JSON has the expected shape."""
    if not isinstance(case, dict):
        return ["case must be a JSON object"]

    errors = []
    for key in ("id", "category", "input", "expected"):
        value = case.get(key)
        if not isinstance(value, str) or not value.strip():
            errors.append(f"{key} must be a non-empty string")

    categories = {"routing_positive", "routing_negative", "boundary", "behavioral"}
    category = case.get("category")
    if isinstance(category, str) and category not in categories:
        errors.append("invalid category")

    rubric = case.get("rubric")
    if category == "behavioral":
        if not isinstance(rubric, dict) or not rubric:
            errors.append("behavioral cases require a non-empty rubric object")
    if rubric is not None:
        if not isinstance(rubric, dict) or not rubric:
            errors.append("rubric must be a non-empty object when provided")
        else:
            for key, weight in rubric.items():
                if not isinstance(key, str) or not key.strip():
                    errors.append("rubric keys must be non-empty strings")
                    continue
                if isinstance(weight, bool) or not isinstance(weight, (int, float)) or weight <= 0 or (isinstance(weight, float) and not isfinite(weight)):
                    errors.append(f"rubric weight for {key!r} must be a finite positive number")
    return errors
