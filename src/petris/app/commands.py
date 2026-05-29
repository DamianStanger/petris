"""Player commands that drive the game service."""

from __future__ import annotations

from enum import Enum


class Command(str, Enum):
    """High-level input commands the application accepts."""

    MOVE_LEFT = "move_left"
    MOVE_RIGHT = "move_right"
    ROTATE_CW = "rotate_cw"
    ROTATE_CCW = "rotate_ccw"
    SOFT_DROP = "soft_drop"
    HARD_DROP = "hard_drop"
    HOLD = "hold"
    SWAP_NEXT = "swap_next"
    PAUSE = "pause"
    RESTART = "restart"
    QUIT_REQUEST = "quit_request"
    CONFIRM = "confirm"
    CANCEL = "cancel"
