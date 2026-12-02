"""Reference-inventory metrics; scores require explicit human adjudication."""
from __future__ import annotations

from dataclasses import dataclass
from typing import Iterable


@dataclass(frozen=True)
class CoverageReport:
    status: str
    precision: float | None
    recall: float | None
    f1: float | None
    matched: tuple[str, ...]
    omissions: tuple[str, ...]
    unsupported: tuple[str, ...]


def score_reference_coverage(
    reference_ids: Iterable[str] | None,
    extracted_ids: Iterable[str],
    adjudicated_matches: Iterable[tuple[str, str]] | None = None,
) -> CoverageReport:
    """Score only explicit extraction↔reference mappings from a human rubric.

    Without a reference inventory or adjudicated mapping, return not_measured;
    never infer semantic matches or manufacture ground truth.
    """
    extracted = list(extracted_ids)
    if any(not isinstance(item, str) or not item.strip() for item in extracted):
        raise ValueError("extracted IDs must be non-empty strings")
    if len(extracted) != len(set(extracted)):
        raise ValueError("extracted IDs must be unique")
    if reference_ids is None:
        return CoverageReport("not_measured", None, None, None, (), (), ())
    reference = list(reference_ids)
    if any(not isinstance(item, str) or not item.strip() for item in reference):
        raise ValueError("reference IDs must be non-empty strings")
    if len(reference) != len(set(reference)):
        raise ValueError("reference IDs must be unique")
    if not reference:
        raise ValueError("reference inventory cannot be empty when scoring")
    if adjudicated_matches is None:
        return CoverageReport("not_measured", None, None, None, (), tuple(reference), tuple(extracted))
    pairs = list(adjudicated_matches)
    matched_refs: set[str] = set()
    matched_extractions: set[str] = set()
    for pair in pairs:
        if not isinstance(pair, (tuple, list)) or len(pair) != 2:
            raise ValueError("each adjudicated match must be (extracted_id, reference_id)")
        extracted_id, reference_id = pair
        if extracted_id not in extracted or reference_id not in reference:
            raise ValueError("adjudicated match references an unknown item")
        if extracted_id in matched_extractions or reference_id in matched_refs:
            raise ValueError("adjudicated matches must be one-to-one")
        matched_extractions.add(extracted_id)
        matched_refs.add(reference_id)
    tp = len(matched_refs)
    precision = tp / len(extracted) if extracted else 0.0
    recall = tp / len(reference)
    f1 = 2 * precision * recall / (precision + recall) if precision + recall else 0.0
    return CoverageReport(
        "measured_from_adjudication", precision, recall, f1,
        tuple(sorted(matched_refs)),
        tuple(sorted(set(reference) - matched_refs)),
        tuple(sorted(set(extracted) - matched_extractions)),
    )
