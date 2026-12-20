import pytest
from pydantic import ValidationError

from rumor_to_fact.llm.base import ChatClient, ChatMessage, ChatRequest, ChatResult, LLMError


def make_request() -> ChatRequest:
    return ChatRequest(
        model="vendor/model",
        messages=(
            ChatMessage(role="system", content="Eres un asistente útil."),
            ChatMessage(role="user", content="Traduce: «habría dimitido»"),
        ),
        temperature=0.0,
        max_tokens=700,
    )


def test_a_request_has_no_seed_and_no_response_format_unless_asked() -> None:
    request = make_request()

    assert request.seed is None
    assert request.response_format is None


def test_a_request_is_immutable() -> None:
    request = make_request()

    with pytest.raises(ValidationError):
        request.temperature = 1.0  # type: ignore[misc]


def test_a_message_rejects_an_unknown_role() -> None:
    with pytest.raises(ValidationError):
        ChatMessage.model_validate({"role": "tool", "content": "x"})


def test_equal_requests_serialise_to_the_same_json() -> None:
    assert make_request().model_dump_json() == make_request().model_dump_json()


def test_a_result_defaults_to_an_uncached_answer_without_usage() -> None:
    result = ChatResult(text="hola", model="vendor/model")

    assert result.provider is None
    assert (result.prompt_tokens, result.completion_tokens, result.latency_ms) == (0, 0, 0)
    assert result.cost_usd is None
    assert result.cached is False
    assert result.raw == {}


def test_results_do_not_share_their_raw_payload() -> None:
    first = ChatResult(text="a", model="m")
    second = ChatResult(text="b", model="m")

    first.raw["touched"] = True

    assert second.raw == {}


def test_llm_error_is_an_exception() -> None:
    assert issubclass(LLMError, Exception)


def test_any_object_with_a_matching_complete_method_is_a_chat_client() -> None:
    class Echo:
        def complete(self, request: ChatRequest) -> ChatResult:
            return ChatResult(text=request.messages[-1].content, model=request.model)

    client: ChatClient = Echo()

    assert client.complete(make_request()).text == "Traduce: «habría dimitido»"
