"""Pygame keyboard adapter: translates key events into application commands."""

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
}


def poll_commands(key_map: Mapping[int, Command] | None = None) -> list[Command]:
    """Drain the Pygame event queue and convert keydowns to commands."""
    mapping = key_map or DEFAULT_KEY_MAP
    commands: list[Command] = []
    for event in pygame.event.get():
        if event.type == pygame.QUIT:
            commands.append(Command.PAUSE)
        elif event.type == pygame.KEYDOWN:
            cmd = mapping.get(event.key)
            if cmd is not None:
                commands.append(cmd)
    return commands
