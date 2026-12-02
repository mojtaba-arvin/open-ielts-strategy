"""Metadata-only transcript completion gate.

The caller supplies text to its extraction engine; this object deliberately
discards it and retains only counters. A single message is complete by
default. Callers receiving an explicitly multi-part source can mark earlier
chunks as non-final and the last chunk as final.
"""
from __future__ import annotations

from dataclasses import dataclass

from open_ielts_strategy.agent_hooks import HookEvent


@dataclass(frozen=True)
class IntakeStatus:
    chunk_count: int
    accounted_count: int
    complete: bool


class TranscriptIntake:
    def __init__(self) -> None:
        self._chunk_count = 0
        self._accounted: set[int] = set()
        self._complete = False

    def receive_chunk(self, text: str, *, final: bool = True) -> int:
        if self._complete:
            raise RuntimeError("transcript intake is already complete")
        if not isinstance(text, str) or not text.strip():
            raise ValueError("transcript chunk must be non-empty text")
        self._chunk_count += 1
        if final:
            self._complete = True
        return self._chunk_count

    def mark_segment_accounted(self, chunk_number: int) -> None:
        if type(chunk_number) is not int or not 1 <= chunk_number <= self._chunk_count:
            raise ValueError("chunk number is outside the received range")
        self._accounted.add(chunk_number)

    def mark_complete(self) -> bool:
        """Explicitly complete an intake after a caller-managed multi-part input."""
        self._complete = self._chunk_count > 0
        return self._complete

    @property
    def status(self) -> IntakeStatus:
        return IntakeStatus(self._chunk_count, len(self._accounted), self._complete)

    def completion_event(self) -> HookEvent:
        return HookEvent("after_segment", {
            "source_complete": self._complete,
            "all_segments_accounted": self._chunk_count > 0 and len(self._accounted) == self._chunk_count,
            "chunk_count": self._chunk_count,
            "accounted_count": len(self._accounted),
        })
