"""Platform-aware user data path resolution."""

from __future__ import annotations

import os
from pathlib import Path

APP_DIRNAME = "petris"


def user_data_dir(env: dict[str, str] | None = None) -> Path:
    """Return the directory where Petris should store data files.

    Respects XDG_DATA_HOME on Linux; otherwise falls back to ``~/.local/share``.
    """
    environ = env if env is not None else dict(os.environ)
    xdg = environ.get("XDG_DATA_HOME")
    base = Path(xdg) if xdg else Path(environ.get("HOME", "")) / ".local" / "share"
    return base / APP_DIRNAME
