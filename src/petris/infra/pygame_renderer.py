"""Pygame-based renderer for the Petris playfield and HUD."""

from __future__ import annotations

import pygame

from petris.domain.constants import BOARD_HEIGHT, BOARD_WIDTH
from petris.domain.rules import GameState, ghost_row
from petris.domain.tetromino import PieceType

CELL_SIZE = 28
HUD_WIDTH = 200
WINDOW_WIDTH = BOARD_WIDTH * CELL_SIZE + HUD_WIDTH
WINDOW_HEIGHT = BOARD_HEIGHT * CELL_SIZE

COLORS: dict[PieceType, tuple[int, int, int]] = {
    PieceType.I: (0, 240, 240),
    PieceType.O: (240, 240, 0),
    PieceType.T: (160, 0, 240),
    PieceType.S: (0, 240, 0),
    PieceType.Z: (240, 0, 0),
    PieceType.J: (0, 0, 240),
    PieceType.L: (240, 160, 0),
}
BG_COLOR = (15, 15, 25)
GRID_COLOR = (40, 40, 55)
GHOST_COLOR = (90, 90, 110)
TEXT_COLOR = (230, 230, 240)


class PygameRenderer:
    """Draws the game state to a Pygame display surface."""

    def __init__(self, surface: pygame.Surface) -> None:
        self._surface = surface
        self._font = pygame.font.SysFont("monospace", 18)

    def draw(self, state: GameState, paused: bool) -> None:
        self._surface.fill(BG_COLOR)
        self._draw_board(state)
        self._draw_ghost(state)
        self._draw_active(state)
        self._draw_hud(state, paused)
        pygame.display.flip()

    def _draw_board(self, state: GameState) -> None:
        for row in range(BOARD_HEIGHT):
            for col in range(BOARD_WIDTH):
                rect = pygame.Rect(col * CELL_SIZE, row * CELL_SIZE, CELL_SIZE, CELL_SIZE)
                cell = state.board.cells[row][col]
                if cell is None:
                    pygame.draw.rect(self._surface, GRID_COLOR, rect, 1)
                else:
                    pygame.draw.rect(self._surface, COLORS[cell], rect)

    def _draw_ghost(self, state: GameState) -> None:
        if state.active is None:
            return
        landing_row = ghost_row(state)
        if landing_row is None:
            return
        ghost = state.active
        dr = landing_row - ghost.row
        for r, c in ghost.cells():
            rect = pygame.Rect(c * CELL_SIZE, (r + dr) * CELL_SIZE, CELL_SIZE, CELL_SIZE)
            pygame.draw.rect(self._surface, GHOST_COLOR, rect, 2)

    def _draw_active(self, state: GameState) -> None:
        if state.active is None:
            return
        color = COLORS[state.active.piece_type]
        for r, c in state.active.cells():
            rect = pygame.Rect(c * CELL_SIZE, r * CELL_SIZE, CELL_SIZE, CELL_SIZE)
            pygame.draw.rect(self._surface, color, rect)

    def _draw_hud(self, state: GameState, paused: bool) -> None:
        x = BOARD_WIDTH * CELL_SIZE + 12
        lines = [
            f"Score: {state.score.score}",
            f"Level: {state.score.level}",
            f"Lines: {state.score.lines_cleared}",
            f"Hold:  {state.hold.value if state.hold else '-'}",
        ]
        if paused:
            lines.append("[PAUSED]")
        if state.game_over:
            lines.append("GAME OVER")
            lines.append("Press R to restart")
        for index, line in enumerate(lines):
            surface = self._font.render(line, True, TEXT_COLOR)
            self._surface.blit(surface, (x, 12 + index * 24))
