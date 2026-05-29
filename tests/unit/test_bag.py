"""Unit tests for the seven-bag randomizer."""

from __future__ import annotations

import random

import pytest

from petris.domain.bag import SevenBag
from petris.domain.tetromino import PieceType


def test_bag_yields_seven_unique_pieces_per_bag() -> None:
    bag = SevenBag(random.Random(0))
    first_seven = [bag.next_piece() for _ in range(7)]
    assert set(first_seven) == set(PieceType)


def test_deterministic_sequence_with_same_seed() -> None:
    a = SevenBag(random.Random(42))
    b = SevenBag(random.Random(42))
    assert [a.next_piece() for _ in range(14)] == [b.next_piece() for _ in range(14)]


def test_peek_does_not_consume() -> None:
    bag = SevenBag(random.Random(1))
    peeked = bag.peek(3)
    consumed = [bag.next_piece() for _ in range(3)]
    assert peeked == consumed


def test_peek_negative_raises() -> None:
    bag = SevenBag(random.Random(0))
    with pytest.raises(ValueError):
        bag.peek(-1)


def test_peek_zero_returns_empty() -> None:
    bag = SevenBag(random.Random(0))
    assert bag.peek(0) == []


def test_default_rng_is_used_when_none_supplied() -> None:
    bag = SevenBag()
    pieces = [bag.next_piece() for _ in range(7)]
    assert set(pieces) == set(PieceType)
