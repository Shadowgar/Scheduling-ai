"""Simple in-memory store for supervisor chat history and workflow memory."""
from __future__ import annotations

from collections import deque
from dataclasses import dataclass
from typing import Deque, Dict, Iterable, Tuple


@dataclass(slots=True)
class MemoryRecord:
    request_id: str
    prompt: str
    response: str


class MemoryStore:
    """Stores recent interactions for conversational continuity."""

    def __init__(self, max_entries: int = 50) -> None:
        self._events: Deque[MemoryRecord] = deque(maxlen=max_entries)

    def remember(self, record: MemoryRecord) -> None:
        self._events.append(record)

    def recall(self, limit: int = 10) -> Iterable[MemoryRecord]:
        yield from list(self._events)[-limit:]

    def export(self) -> Dict[str, Tuple[str, str]]:
        return {record.request_id: (record.prompt, record.response) for record in self._events}
