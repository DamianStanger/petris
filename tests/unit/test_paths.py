"""Unit tests for user data path resolution."""

from __future__ import annotations

from petris.infra.paths import APP_DIRNAME, user_data_dir


def test_xdg_data_home_is_respected() -> None:
    path = user_data_dir({"XDG_DATA_HOME": "/tmp/xdg-test", "HOME": "/home/test"})
    assert path.as_posix() == f"/tmp/xdg-test/{APP_DIRNAME}"


def test_fallback_uses_home_local_share() -> None:
    path = user_data_dir({"HOME": "/home/test"})
    assert path.as_posix() == f"/home/test/.local/share/{APP_DIRNAME}"


def test_default_environment_is_used_when_not_provided() -> None:
    path = user_data_dir()
    assert path.name == APP_DIRNAME
