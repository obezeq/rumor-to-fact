import socket

import pytest

from rumor_to_fact.settings import load_settings


def test_no_test_can_see_an_api_key() -> None:
    assert load_settings().openrouter_api_key is None


def test_no_test_can_open_a_network_connection() -> None:
    with socket.socket() as connection, pytest.raises(RuntimeError, match="network"):
        connection.connect(("127.0.0.1", 9))
