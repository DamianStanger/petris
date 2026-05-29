"""Seven-bag random tetromino generator with injectable randomness."""

from __future__ import annotations

import random
from collections import deque
from collections.abc import Iterable

from petris.domain.tetromino import PieceType


class SevenBag:
    """Yields tetromino types using the standard 7-bag randomization.

    The RNG is injected so tests can produce deterministic sequences.
    """

    def __init__(self, rng: random.Random | None = None) -> None:
        self._rng = rng if rng is not None else random.Random()
        self._queue: deque[PieceType] = deque()

    def _refill(self) -> None:
        bag = list(PieceType)
        self._rng.shuffle(bag)
        self._queue.extend(bag)

    def next_piece(self) -> PieceType:
        """Return the next tetromino type."""
        if not self._queue:
            self._refill()
        return self._queue.popleft()

    def peek(self, count: int) -> list[PieceType]:
        """Return the next ``count`` pieces without consuming them."""
        if count < 0:
            raise ValueError("count must be non-negative")
        while len(self._queue) < count:
            self._refill()
        return list(self._take(count))

    def _take(self, count: int) -> Iterable[PieceType]:
        for index, piece in enumerate(self._queue):
            if index >= count:
                break
            yield piece
