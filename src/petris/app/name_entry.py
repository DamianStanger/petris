"""Arcade-style 3-letter name entry state machine."""

from __future__ import annotations

import string
from dataclasses import dataclass, field

NAME_LENGTH = 3
ALPHABET: str = string.ascii_uppercase


@dataclass
class NameEntryState:
    """Three-slot letter selector (A-Z) with a moving cursor."""

    letters: list[str] = field(default_factory=lambda: [ALPHABET[0]] * NAME_LENGTH)
    cursor: int = 0
    committed: bool = False

    def letter_up(self) -> None:
        """Advance the current letter (A -> B -> ... -> Z -> A)."""
        index = ALPHABET.index(self.letters[self.cursor])
        self.letters[self.cursor] = ALPHABET[(index + 1) % len(ALPHABET)]

    def letter_down(self) -> None:
        """Step the current letter backward (A -> Z -> Y -> ...)."""
        index = ALPHABET.index(self.letters[self.cursor])
        self.letters[self.cursor] = ALPHABET[(index - 1) % len(ALPHABET)]

    def cursor_next(self) -> None:
        """Move cursor right; clamped at the last slot."""
        if self.cursor < NAME_LENGTH - 1:
            self.cursor += 1

    def cursor_prev(self) -> None:
        """Move cursor left; clamped at 0."""
        if self.cursor > 0:
            self.cursor -= 1

    def commit(self) -> None:
        """Mark the name as committed for submission."""
        self.committed = True

    def name(self) -> str:
        """Return the assembled three-letter name."""
        return "".join(self.letters)
