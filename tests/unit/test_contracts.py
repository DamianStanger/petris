"""Unit tests for app contracts (protocol structural checks)."""

from __future__ import annotations

from collections.abc import Mapping

from petris.app.contracts import Clock, ConfigStorage, HighscoreStorage


class DummyClock:
    def now(self) -> float:
        return 1.0


class DummyConfig:
    def load(self) -> Mapping[str, object]:
        return {}

    def save(self, config: Mapping[str, object]) -> None:
        return None


class DummyScores:
    def load(self) -> list[Mapping[str, object]]:
        return []

    def save(self, entries: list[Mapping[str, object]]) -> None:
        return None


def test_protocols_are_structurally_satisfied() -> None:
    assert isinstance(DummyClock(), Clock)
    assert isinstance(DummyConfig(), ConfigStorage)
    assert isinstance(DummyScores(), HighscoreStorage)
