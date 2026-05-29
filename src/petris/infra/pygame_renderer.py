"""Pygame-based renderer for Petris: gameplay, highscores, quit dialog, name entry."""

from __future__ import annotations

from collections.abc import Mapping

import pygame

from petris.app.app_controller import AppController, AppMode
from petris.domain.constants import BOARD_HEIGHT, BOARD_WIDTH
from petris.domain.rules import GameState, ghost_row
from petris.domain.tetromino import PieceType

CELL_SIZE = 28
HUD_WIDTH = 220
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
PANEL_COLOR = (25, 25, 40)
GRID_COLOR = (40, 40, 55)
GHOST_COLOR = (90, 90, 110)
TEXT_COLOR = (230, 230, 240)
ACCENT_COLOR = (255, 220, 80)


class PygameRenderer:
    """Draws the current app state to a Pygame display surface."""

    def __init__(self, surface: pygame.Surface) -> None:
        self._surface = surface
        self._font = pygame.font.SysFont("monospace", 18)
        self._big = pygame.font.SysFont("monospace", 32, bold=True)

    def draw(self, controller: AppController) -> None:
        self._surface.fill(BG_COLOR)
        if controller.mode in (AppMode.PLAYING, AppMode.PAUSED):
            self._draw_game(controller.game.state, controller.mode is AppMode.PAUSED)
        if controller.mode is AppMode.BOOT_HIGHSCORES:
            self._draw_highscores(controller.highscores_snapshot)
        if controller.mode is AppMode.QUIT_CONFIRM:
            self._draw_quit_confirm(controller.quit_confirm.yes_selected)
        if controller.mode is AppMode.NAME_ENTRY:
            self._draw_name_entry(
                controller.name_entry.letters,
                controller.name_entry.cursor,
                controller.game.state.score.score,
            )
        pygame.display.flip()

    def _draw_game(self, state: GameState, paused: bool) -> None:
        self._draw_board(state)
        self._draw_ghost(state)
        self._draw_active(state)
        self._draw_hud(state, paused)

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
        dr = landing_row - state.active.row
        for r, c in state.active.cells():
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
            "",
            "Q: quit",
            "P: pause",
        ]
        if paused:
            lines.append("[PAUSED]")
        for index, line in enumerate(lines):
            surface = self._font.render(line, True, TEXT_COLOR)
            self._surface.blit(surface, (x, 12 + index * 22))

    def _draw_highscores(self, entries: list[Mapping[str, object]]) -> None:
        title = self._big.render("PETRIS", True, ACCENT_COLOR)
        subtitle = self._font.render("HIGH SCORES", True, TEXT_COLOR)
        self._surface.blit(title, (WINDOW_WIDTH // 2 - title.get_width() // 2, 40))
        self._surface.blit(subtitle, (WINDOW_WIDTH // 2 - subtitle.get_width() // 2, 90))
        if not entries:
            empty = self._font.render("(no scores yet)", True, TEXT_COLOR)
            self._surface.blit(empty, (WINDOW_WIDTH // 2 - empty.get_width() // 2, 140))
        else:
            for index, entry in enumerate(entries[:10]):
                row = self._font.render(
                    f"{index + 1:2}. {entry['name']!s:>3}  {int(entry['score']):>8}",
                    True,
                    TEXT_COLOR,
                )
                self._surface.blit(row, (WINDOW_WIDTH // 2 - 100, 140 + index * 24))
        prompt = self._font.render("Press ENTER to play   |   Q to quit", True, ACCENT_COLOR)
        self._surface.blit(
            prompt, (WINDOW_WIDTH // 2 - prompt.get_width() // 2, WINDOW_HEIGHT - 40)
        )

    def _draw_quit_confirm(self, yes_selected: bool) -> None:
        panel = pygame.Rect(0, 0, 360, 160)
        panel.center = (WINDOW_WIDTH // 2, WINDOW_HEIGHT // 2)
        pygame.draw.rect(self._surface, PANEL_COLOR, panel)
        pygame.draw.rect(self._surface, ACCENT_COLOR, panel, 2)
        question = self._font.render("Quit Petris?", True, TEXT_COLOR)
        self._surface.blit(question, (panel.centerx - question.get_width() // 2, panel.top + 24))
        yes_color = ACCENT_COLOR if yes_selected else TEXT_COLOR
        no_color = ACCENT_COLOR if not yes_selected else TEXT_COLOR
        yes_label = self._font.render("[ Yes ]", True, yes_color)
        no_label = self._font.render("[ No ]", True, no_color)
        self._surface.blit(yes_label, (panel.centerx - 80, panel.bottom - 60))
        self._surface.blit(no_label, (panel.centerx + 20, panel.bottom - 60))
        hint = self._font.render("Left/Right to choose, Enter to confirm", True, TEXT_COLOR)
        self._surface.blit(hint, (panel.centerx - hint.get_width() // 2, panel.bottom - 28))

    def _draw_name_entry(self, letters: list[str], cursor: int, score: int) -> None:
        title = self._big.render("NEW HIGH SCORE!", True, ACCENT_COLOR)
        self._surface.blit(title, (WINDOW_WIDTH // 2 - title.get_width() // 2, 80))
        score_label = self._font.render(f"Score: {score}", True, TEXT_COLOR)
        self._surface.blit(score_label, (WINDOW_WIDTH // 2 - score_label.get_width() // 2, 130))
        for index, letter in enumerate(letters):
            color = ACCENT_COLOR if index == cursor else TEXT_COLOR
            glyph = self._big.render(letter, True, color)
            x = WINDOW_WIDTH // 2 - 60 + index * 50
            self._surface.blit(glyph, (x, 200))
            if index == cursor:
                underline = pygame.Rect(x - 4, 200 + glyph.get_height() + 4, 36, 3)
                pygame.draw.rect(self._surface, ACCENT_COLOR, underline)
        hint_lines = [
            "Up/Z: next letter   Down: previous letter",
            "Left/Right: move cursor   Enter: confirm",
        ]
        for index, line in enumerate(hint_lines):
            surface = self._font.render(line, True, TEXT_COLOR)
            self._surface.blit(
                surface, (WINDOW_WIDTH // 2 - surface.get_width() // 2, 320 + index * 24)
            )
