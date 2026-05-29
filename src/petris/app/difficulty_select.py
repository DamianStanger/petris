"""Boot-screen difficulty selector state."""

from __future__ import annotations

from dataclasses import dataclass, field

from petris.domain.difficulty import Difficulty, all_difficulties


@dataclass
class DifficultySelectState:
    """A horizontal selector across the available difficulties."""

    options: list[Difficulty] = field(default_factory=all_difficulties)
    cursor: int = 1  # default to NORMAL

    def next(self) -> None:
        self.cursor = (self.cursor + 1) % len(self.options)

    def prev(self) -> None:
        self.cursor = (self.cursor - 1) % len(self.options)

    @property
    def selected(self) -> Difficulty:
        return self.options[self.cursor]
