"""Unit tests for command enum identity."""

from __future__ import annotations

from petris.app.commands import Command


def test_all_commands_have_unique_values() -> None:
    values = [command.value for command in Command]
    assert len(values) == len(set(values))


def test_commands_string_round_trip() -> None:
    for command in Command:
        assert Command(command.value) is command
