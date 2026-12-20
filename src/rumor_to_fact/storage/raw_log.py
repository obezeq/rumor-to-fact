"""Append-only JSONL log of raw API exchanges: the evidence behind ``resultados.csv``."""

import json
import re
from pathlib import Path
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
# json.dumps leaves these three line separators unescaped; escaping them keeps one record
# per line for every reader, including str.splitlines().
_LINE_SEPARATORS = str.maketrans({"\u2028": "\\u2028", "\u2029": "\\u2029", "\x85": "\\u0085"})


class RawLog:
    """An append-only JSONL file, one record per line.

    Callers must not pass secrets in. As a second line of defence, records are scrubbed
    before they are written: the value of any credential field (``Authorization``,
    ``api_key``...) and any OpenRouter-key-shaped text is replaced by ``REDACTED``.
    """

    def __init__(self, path: Path) -> None:
        """Bind the log to ``path``; the file and its directory are created on first use."""
        self.path = path

    def append(self, record: dict[str, Any]) -> None:
        """Append one record as a single JSON line.

        Raises:
            TypeError: If the record holds a value that JSON cannot represent. Nothing is
                written in that case.
        """
        line = json.dumps(_scrub(record), ensure_ascii=False).translate(_LINE_SEPARATORS)
        self.path.parent.mkdir(parents=True, exist_ok=True)
        with self.path.open("a", encoding="utf-8", newline="\n") as handle:
            handle.write(f"{line}\n")


def _scrub(value: Any) -> Any:
    if isinstance(value, dict):
        return {
            key: REDACTED if _is_credential_field(key) else _scrub(item)
            for key, item in value.items()
        }
    if isinstance(value, list | tuple):
        return [_scrub(item) for item in value]
    if isinstance(value, str):
        return _KEY_SHAPED_TEXT.sub(REDACTED, value)
    return value


def _is_credential_field(key: object) -> bool:
    return isinstance(key, str) and key.casefold() in _CREDENTIAL_FIELDS
