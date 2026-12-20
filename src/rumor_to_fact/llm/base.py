"""The chat-completion port: the only view of a language model the use cases depend on."""

from typing import Any, Literal, Protocol

from pydantic import BaseModel, Field


class LLMError(Exception):
    """A chat completion could not be obtained."""


class ChatMessage(BaseModel, frozen=True):
    """One message of a conversation."""

    role: Literal["system", "user", "assistant"]
    content: str


class ChatRequest(BaseModel, frozen=True):
    """Everything a provider needs to produce one completion."""

    model: str
    messages: tuple[ChatMessage, ...]
    temperature: float
    max_tokens: int
    seed: int | None = None
    response_format: dict[str, Any] | None = None


class ChatResult(BaseModel, frozen=True):
    """One completion plus the bookkeeping worth keeping as evidence."""

    text: str
    model: str
    provider: str | None = None
    prompt_tokens: int = 0
    completion_tokens: int = 0
    cost_usd: float | None = None
    latency_ms: int = 0
    cached: bool = False
    raw: dict[str, Any] = Field(default_factory=dict)


class ChatClient(Protocol):
    """Anything that can answer a chat request."""

    def complete(self, request: ChatRequest) -> ChatResult:
        """Return the completion for ``request``.

        Raises:
            LLMError: If no completion could be obtained.
        """
        ...
