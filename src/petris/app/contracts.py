"""Protocol definitions decoupling the application from infrastructure adapters."""

from __future__ import annotations

from collections.abc import Mapping
from typing import Protocol, runtime_checkable


@runtime_checkable
class Clock(Protocol):
    """Monotonic clock used to compute frame delta-time."""

    def now(self) -> float:
        """Return current time in seconds."""


@runtime_checkable
class ConfigStorage(Protocol):
    """Reads and writes the user configuration document."""

    def load(self) -> Mapping[str, object]:
        """Return the current configuration, merged with defaults."""

    def save(self, config: Mapping[str, object]) -> None:
        """Persist the given configuration atomically."""


@runtime_checkable
class HighscoreStorage(Protocol):
    """Reads and writes the highscores list."""

    def load(self) -> list[Mapping[str, object]]:
        """Return the current highscore entries (highest first)."""

    def save(self, entries: list[Mapping[str, object]]) -> None:
        """Persist the given highscore list atomically."""
