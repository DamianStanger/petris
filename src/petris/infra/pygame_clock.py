"""Pygame clock wrapper providing frame delta-time."""

from __future__ import annotations

import pygame

TARGET_FPS = 60


class PygameClock:
    """Thin adapter over pygame.time.Clock returning seconds-per-frame."""

    def __init__(self, fps: int = TARGET_FPS) -> None:
        self._clock = pygame.time.Clock()
        self._fps = fps

    def tick(self) -> float:
        ms = self._clock.tick(self._fps)
        return ms / 1000.0
