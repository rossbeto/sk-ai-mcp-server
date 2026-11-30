"""The example data behind the tools: an in-memory notes store (replace with your system's API)."""

from __future__ import annotations

import itertools
from dataclasses import dataclass, field


@dataclass(frozen=True, slots=True)
class Note:
    id: int
    title: str
    body: str
    tags: tuple[str, ...] = ()


@dataclass
class NotesStore:
    _notes: dict[int, Note] = field(default_factory=dict)
    _ids: itertools.count[int] = field(default_factory=lambda: itertools.count(1))

    def add(self, title: str, body: str, tags: tuple[str, ...] = ()) -> Note:
        if not title.strip():
            raise ValueError("title must not be empty")
        note = Note(next(self._ids), title.strip(), body, tags)
        self._notes[note.id] = note
        return note

    def get(self, note_id: int) -> Note | None:
        return self._notes.get(note_id)

    def search(self, query: str, limit: int = 10) -> list[Note]:
        words = query.lower().split()
        hits = [
            n
            for n in self._notes.values()
            if all(w in f"{n.title} {n.body}".lower() for w in words)
        ]
        return hits[:limit]


def seeded() -> NotesStore:
    store = NotesStore()
    store.add(
        "Refund policy", "Customers may request a refund within 30 days of purchase.", ("policy",)
    )
    store.add("Shipping", "Shipping takes five days within the EU.", ("logistics",))
    return store
