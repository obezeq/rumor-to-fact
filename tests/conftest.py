"""Isolation shared by every test: no real API key and no network.

Every Spanish string under ``tests/`` is a synthetic fixture; see ``tests/README.md``.
"""

import socket

import pytest


class NetworkAccessError(RuntimeError):
    """A test tried to open a network connection."""


@pytest.fixture(autouse=True)
def _no_api_key(monkeypatch: pytest.MonkeyPatch) -> None:
    """Blank the API key: a blank environment value wins over the developer's ``.env``."""
    monkeypatch.setenv("OPENROUTER_API_KEY", "")


@pytest.fixture(autouse=True)
def _plain_help(monkeypatch: pytest.MonkeyPatch) -> None:
    """Print the help without styles: Typer forces them on GitHub Actions and splits the options."""
    monkeypatch.setattr("typer.rich_utils.FORCE_TERMINAL", None)


@pytest.fixture(autouse=True)
def _no_network(monkeypatch: pytest.MonkeyPatch) -> None:
    """Make every socket connection fail, so a forgotten mock cannot reach a paid API."""

    def refuse(*args: object, **kwargs: object) -> None:
        raise NetworkAccessError("tests must not open network connections")

    monkeypatch.setattr(socket.socket, "connect", refuse)
    monkeypatch.setattr(socket.socket, "connect_ex", refuse)
