"""Offline lexical index and contract validation for private knowledge records."""
from __future__ import annotations

import json
import re
from collections import Counter
from pathlib import Path
from typing import Any, Iterable

_WORDS = re.compile(r"[^\w]+", re.UNICODE)


def _terms(value: str) -> list[str]:
    return [term for term in _WORDS.sub(" ", value.casefold()).split() if len(term) > 1]


def validate_private_items(items: Iterable[dict[str, Any]], schema_path: str | Path) -> list[str]:
    """Validate records and relationship integrity using the optional jsonschema extra."""
    try:
        from jsonschema import Draft202012Validator
    except ImportError as exc:
        raise RuntimeError("install the schema-validation extra to validate knowledge records") from exc
    schema = json.loads(Path(schema_path).read_text(encoding="utf-8"))
    validator = Draft202012Validator(schema)
    records = list(items)
    errors: list[str] = []
    ids: set[str] = set()
    for index, record in enumerate(records):
        if not isinstance(record, dict):
            errors.append(f"item[{index}]: expected object")
            continue
        item_id = record.get("id")
        if isinstance(item_id, str):
            if item_id in ids:
                errors.append(f"item[{index}]: duplicate id {item_id}")
            ids.add(item_id)
        for error in sorted(validator.iter_errors(record), key=lambda err: tuple(str(part) for part in err.path)):
            location = ".".join(str(part) for part in error.path) or "$"
            errors.append(f"item[{index}] {location}: {error.message}")
    for index, record in enumerate(records):
        if not isinstance(record, dict):
            continue
        relationships = record.get("relationships", [])
        if not isinstance(relationships, list):
            continue
        for relationship in relationships:
            target = relationship.get("target_id") if isinstance(relationship, dict) else None
            if target not in ids:
                errors.append(f"item[{index}]: relationship target is missing")
    return errors


class KnowledgeIndex:
    """Small deterministic lexical index with explicit metadata filters."""

    TEXT_FIELDS = ("title", "principle", "explanation", "keywords", "topics",
                   "subtopics", "learner_problem", "questions_answered")

    def __init__(self, records: Iterable[dict[str, Any]]) -> None:
        self._records = []
        self._documents = []
        seen = set()
        for record in records:
            if not isinstance(record, dict) or not isinstance(record.get("id"), str):
                raise ValueError("every indexed record must be an object with an id")
            if record["id"] in seen:
                raise ValueError(f"duplicate knowledge id: {record['id']}")
            seen.add(record["id"])
            self._records.append(record)
            terms: list[str] = []
            for field in self.TEXT_FIELDS:
                value = record.get(field, [])
                if isinstance(value, str):
                    terms.extend(_terms(value))
                elif isinstance(value, list):
                    terms.extend(term for item in value if isinstance(item, str) for term in _terms(item))
            self._documents.append(Counter(terms))

    def search(self, query: str, filters: dict[str, Any] | None = None, limit: int = 10) -> list[dict[str, Any]]:
        if not isinstance(query, str) or not query.strip():
            raise ValueError("query must be non-empty text")
        if type(limit) is not int or limit < 1:
            raise ValueError("limit must be a positive integer")
        filters = filters or {}
        query_terms = _terms(query)
        if not query_terms:
            return []
        scored = []
        for record, document in zip(self._records, self._documents):
            if not _matches_filters(record, filters):
                continue
            score = sum(document[term] for term in query_terms)
            if score:
                scored.append((score, record["id"], record))
        scored.sort(key=lambda row: (-row[0], row[1]))
        return [record for _, _, record in scored[:limit]]


def _matches_filters(record: dict[str, Any], filters: dict[str, Any]) -> bool:
    for field, expected in filters.items():
        actual = record.get(field)
        if isinstance(actual, list):
            values = set(actual)
            wanted = set(expected if isinstance(expected, list) else [expected])
            if not values.intersection(wanted):
                return False
        elif actual != expected:
            return False
    return True
