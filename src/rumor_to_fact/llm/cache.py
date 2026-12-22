"""A disk cache in front of any chat client, so a repeated request costs nothing.

Entries are content-addressed: the file name is the SHA-256 of the canonical JSON of the
request, so the same model, messages and parameters always map to the same entry and any
difference maps to another one. An entry holds the request and the result, never the API
key: neither of them carries credentials.
"""

import contextlib
import hashlib
import json
import threading
from collections.abc import Callable
from pathlib import Path

from pydantic import ValidationError

from rumor_to_fact.llm.base import ChatClient, ChatRequest, ChatResult
from rumor_to_fact.settings import repo_root


def default_cache_dir() -> Path:
    """Return the git-ignored directory where cached completions are kept."""
    return repo_root() / ".cache" / "llm"


def cache_key(request: ChatRequest) -> str:
    """Return the SHA-256 hex digest of the canonical JSON form of ``request``."""
    canonical = json.dumps(
        request.model_dump(mode="json"),
        sort_keys=True,
        separators=(",", ":"),
        ensure_ascii=False,
    )
    return hashlib.sha256(canonical.encode("utf-8")).hexdigest()


class CachedChatClient:
    """A chat client that answers from disk when it has seen the same request before."""

    def __init__(
        self,
        inner: ChatClient,
        directory: Path | None = None,
        *,
        accept: Callable[[ChatResult], bool] | None = None,
    ) -> None:
        """Wrap ``inner``, keeping entries in ``directory`` (``.cache/llm`` by default).

        Args:
            inner: The client asked on a miss.
            directory: Where the entries are kept.
            accept: Tells whether a result is worth storing; a result it refuses is
                returned and asked again next time. By default every result is accepted.
        """
        self._inner = inner
        self._directory = directory if directory is not None else default_cache_dir()
        self._accept = accept

    def complete(self, request: ChatRequest) -> ChatResult:
        """Return the stored result marked ``cached=True``, or ask the wrapped client.

        Only complete answers with text that the ``accept`` check lets through are stored:
        a failure raises before anything is written, and an empty answer or one cut at the
        token limit is no answer, so they are all asked again next time. An entry that
        cannot be written is skipped: the cache is a convenience and must never cost an
        answer that was already obtained.

        Raises:
            LLMError: If the wrapped client fails on a request that is not cached.
        """
        entry = self._directory / f"{cache_key(request)}.json"
        stored = _read_entry(entry)
        if stored is not None:
            return stored.model_copy(update={"cached": True})
        result = self._inner.complete(request)
        if self._is_worth_storing(result):
            with contextlib.suppress(OSError):
                _write_entry(entry, request, result)
        return result

    def _is_worth_storing(self, result: ChatResult) -> bool:
        if result.truncated or not result.text.strip():
            return False
        return self._accept is None or self._accept(result)


def _read_entry(entry: Path) -> ChatResult | None:
    """Return the result stored in ``entry``; a missing or damaged entry is a miss."""
    try:
        stored = json.loads(entry.read_text(encoding="utf-8"))
        return ChatResult.model_validate(stored["result"])
    except (OSError, ValueError, KeyError, TypeError, ValidationError):
        return None


def _write_entry(entry: Path, request: ChatRequest, result: ChatResult) -> None:
    """Write the entry next to its final place and move it over, so readers never see half."""
    content = {"request": request.model_dump(mode="json"), "result": result.model_dump(mode="json")}
    entry.parent.mkdir(parents=True, exist_ok=True)
    temporary = entry.with_name(f"{entry.name}.{threading.get_ident()}.tmp")
    try:
        temporary.write_text(json.dumps(content, ensure_ascii=False, indent=2), encoding="utf-8")
        temporary.replace(entry)
    finally:
        temporary.unlink(missing_ok=True)
