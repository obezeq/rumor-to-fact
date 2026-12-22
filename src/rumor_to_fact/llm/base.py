"""The chat-completion port: the only view of a language model the use cases depend on."""

from typing import Any, Literal, Protocol

from pydantic import BaseModel, Field


class LLMError(Exception):
    """A chat completion could not be obtained.

    Attributes:
        status: The HTTP status behind the failure, when there is one.
    """

    def __init__(self, message: str, *, status: int | None = None) -> None:
        """Keep the message and, when the provider answered, its HTTP status."""
        super().__init__(message)
        self.status = status


class ChatMessage(BaseModel, frozen=True):
    """One message of a conversation."""

    role: Literal["system", "user", "assistant"]
    content: str


class ChatRequest(BaseModel, frozen=True):
    """Everything a provider needs to produce one completion.

    Attributes:
        model: The model id.
        messages: The conversation so far.
        temperature: The sampling temperature.
        max_tokens: The limit on generated tokens.
        seed: The sampling seed, when the request should be repeatable.
        response_format: A structured-output request, when one is wanted.
        reasoning_effort: The reasoning setting to ask for; None asks for none.
        require_parameters: Ask the provider to refuse the request when it cannot honour
            every parameter, instead of ignoring the ones it does not support.
    """

    model: str
    messages: tuple[ChatMessage, ...]
    temperature: float
    max_tokens: int
    seed: int | None = None
    response_format: dict[str, Any] | None = None
    reasoning_effort: str | None = None
    require_parameters: bool = False


class ChatResult(BaseModel, frozen=True):
    """One completion plus the bookkeeping worth keeping as evidence.

    ``finish_reason`` is the provider's reason for stopping: ``"length"`` means the answer
    was cut at the token limit.
    """

    text: str
    model: str
    provider: str | None = None
    finish_reason: str | None = None
    prompt_tokens: int = 0
    completion_tokens: int = 0
    cost_usd: float | None = None
    latency_ms: int = 0
    cached: bool = False
    raw: dict[str, Any] = Field(default_factory=dict)

    @property
    def truncated(self) -> bool:
        """Whether the provider cut the answer at the token limit, with or without text."""
        return self.finish_reason == "length"


class ChatClient(Protocol):
    """Anything that can answer a chat request."""

    def complete(self, request: ChatRequest) -> ChatResult:
        """Return the completion for ``request``.

        Raises:
            LLMError: If no completion could be obtained.
        """
        ...
