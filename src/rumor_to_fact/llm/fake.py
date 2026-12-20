"""An in-memory chat client for tests and offline demos; it never touches the network."""

from collections.abc import Callable

from rumor_to_fact.llm.base import ChatRequest, ChatResult


class FakeChatClient:
    """A chat client that answers from a fixed text or from a function of the request."""

    def __init__(self, reply: Callable[[ChatRequest], str] | str = "ok") -> None:
        """Answer every request with ``reply``, or with ``reply(request)`` if it is callable."""
        self._reply = reply
        self.calls: list[ChatRequest] = []

    def complete(self, request: ChatRequest) -> ChatResult:
        """Record the request and return the configured reply.

        Whatever the reply function raises is propagated, which lets tests simulate a
        failing model.
        """
        self.calls.append(request)
        text = self._reply if isinstance(self._reply, str) else self._reply(request)
        return ChatResult(text=text, model=request.model, provider="fake")
