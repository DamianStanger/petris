"""Pygame keyboard adapter with held-key repeat for soft drop and horizontal moves."""

from __future__ import annotations

from collections.abc import Mapping

import pygame

from petris.app.commands import Command

DEFAULT_KEY_MAP: dict[int, Command] = {
    pygame.K_LEFT: Command.MOVE_LEFT,
    pygame.K_RIGHT: Command.MOVE_RIGHT,
    pygame.K_DOWN: Command.SOFT_DROP,
    pygame.K_SPACE: Command.HARD_DROP,
    pygame.K_UP: Command.ROTATE_CW,
    pygame.K_z: Command.ROTATE_CCW,
    pygame.K_c: Command.HOLD,
    pygame.K_p: Command.PAUSE,
    pygame.K_r: Command.RESTART,
    pygame.K_q: Command.QUIT_REQUEST,
    pygame.K_RETURN: Command.CONFIRM,
    pygame.K_KP_ENTER: Command.CONFIRM,
    pygame.K_ESCAPE: Command.CANCEL,
}

# Keys that should auto-repeat while held (initial delay then steady interval).
REPEAT_INITIAL_MS = 150
REPEAT_INTERVAL_MS = 45
REPEATABLE_KEYS: frozenset[int] = frozenset({pygame.K_LEFT, pygame.K_RIGHT, pygame.K_DOWN})


class PygameInput:
    """Polls events and emits repeated commands for held movement/soft-drop keys."""

    def __init__(self, key_map: Mapping[int, Command] | None = None) -> None:
        self._key_map = dict(key_map or DEFAULT_KEY_MAP)
        self._held: dict[int, float] = {}
        self._elapsed_ms: float = 0.0

    def poll(self, dt_seconds: float) -> list[Command]:
        self._elapsed_ms += dt_seconds * 1000.0
        commands: list[Command] = []
        for event in pygame.event.get():
            if event.type == pygame.QUIT:
                commands.append(Command.QUIT_REQUEST)
            elif event.type == pygame.KEYDOWN:
                cmd = self._key_map.get(event.key)
                if cmd is not None:
                    commands.append(cmd)
                if event.key in REPEATABLE_KEYS:
                    self._held[event.key] = self._elapsed_ms + REPEAT_INITIAL_MS
            elif event.type == pygame.KEYUP:
                self._held.pop(event.key, None)
        for key, next_emit in list(self._held.items()):
            if self._elapsed_ms >= next_emit:
                cmd = self._key_map.get(key)
                if cmd is not None:
                    commands.append(cmd)
                self._held[key] = self._elapsed_ms + REPEAT_INTERVAL_MS
        return commands
