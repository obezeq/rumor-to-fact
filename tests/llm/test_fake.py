import pytest

from rumor_to_fact.llm.base import ChatClient, ChatMessage, ChatRequest, LLMError
from rumor_to_fact.llm.fake import FakeChatClient


def make_request(content: str = "hola", model: str = "vendor/model") -> ChatRequest:
    return ChatRequest(
        model=model,
        messages=(ChatMessage(role="user", content=content),),
        temperature=0.0,
        max_tokens=10,
    )


def test_replies_ok_by_default() -> None:
    assert FakeChatClient().complete(make_request()).text == "ok"


def test_replies_with_a_fixed_text() -> None:
    result = FakeChatClient("respuesta fija").complete(make_request())

    assert result.text == "respuesta fija"


def test_replies_with_a_function_of_the_request() -> None:
    client = FakeChatClient(lambda request: request.messages[-1].content.upper())

    assert client.complete(make_request("hola")).text == "HOLA"


def test_reports_the_requested_model_and_spends_nothing() -> None:
    result = FakeChatClient().complete(make_request(model="vendor/other"))

    assert result.model == "vendor/other"
    assert result.provider == "fake"
    assert result.cost_usd is None
    assert result.cached is False


def test_records_every_request_in_order() -> None:
    client = FakeChatClient()
    first, second = make_request("uno"), make_request("dos")

    client.complete(first)
    client.complete(second)

    assert client.calls == [first, second]


def test_a_failing_reply_function_fails_the_call_but_is_still_recorded() -> None:
    def fail(request: ChatRequest) -> str:
        raise LLMError("model unavailable")

    client = FakeChatClient(fail)

    with pytest.raises(LLMError, match="model unavailable"):
        client.complete(make_request())
    assert len(client.calls) == 1


def test_is_usable_wherever_a_chat_client_is_expected() -> None:
    client: ChatClient = FakeChatClient()

    assert client.complete(make_request()).text == "ok"
