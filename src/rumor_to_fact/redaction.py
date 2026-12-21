"""Removing credentials from anything that is cached, logged, written or shown.

This is the single definition of what counts as a secret: the value of a credential
field, any text shaped like an OpenRouter key, and any secret the caller names.
"""

import re
from collections.abc import Iterable
from typing import Any

REDACTED = "[REDACTED]"

_CREDENTIAL_FIELDS = frozenset(
    {
        "authorization",
        "proxy-authorization",
        "api_key",
        "api-key",
        "apikey",
        "x-api-key",
        "openrouter_api_key",
    }
)
_KEY_SHAPED_TEXT = re.compile(r"sk-or-[A-Za-z0-9_-]+")


def redact(text: str, secrets: Iterable[str] = ()) -> str:
    """Replace every given secret and every OpenRouter-key-shaped text by ``REDACTED``."""
    for secret in secrets:
        if secret:
            text = text.replace(secret, REDACTED)
    return _KEY_SHAPED_TEXT.sub(REDACTED, text)


def scrub(value: Any, secrets: Iterable[str] = ()) -> Any:
    """Return a copy of a JSON-like value with its texts redacted at any depth.

    The value of a credential field (``Authorization``, ``api_key``...) is replaced as a
    whole, whatever it holds. Tuples come back as lists, as JSON would store them.
    """
    known = tuple(secrets)
    if isinstance(value, dict):
        return {
            key: REDACTED if _is_credential_field(key) else scrub(item, known)
            for key, item in value.items()
        }
    if isinstance(value, list | tuple):
        return [scrub(item, known) for item in value]
    if isinstance(value, str):
        return redact(value, known)
    return value


def _is_credential_field(key: object) -> bool:
    return isinstance(key, str) and key.casefold() in _CREDENTIAL_FIELDS
