import json
from pathlib import Path

import pytest

from rumor_to_fact.llm.base import ChatClient, ChatMessage, ChatRequest, ChatResult, LLMError
from rumor_to_fact.llm.cache import CachedChatClient, cache_key
from rumor_to_fact.llm.fake import FakeChatClient


def make_request(content: str = "¿Qué color es éste?", **overrides: object) -> ChatRequest:
    request = ChatRequest(
        model="vendor/model",
        messages=(ChatMessage(role="user", content=content),),
        temperature=0.0,
        max_tokens=700,
        seed=7,
    )
    return request.model_copy(update=overrides)


def cache_files(directory: Path) -> list[Path]:
    return sorted(directory.glob("*.json"))


def test_a_miss_calls_the_wrapped_client_and_stores_the_answer(tmp_path: Path) -> None:
    inner = FakeChatClient("Una respuesta «citada».")
    client = CachedChatClient(inner, tmp_path / "llm")

    result = client.complete(make_request())

    assert result.text == "Una respuesta «citada»."
    assert result.cached is False
    assert len(inner.calls) == 1
    assert [path.name for path in cache_files(tmp_path / "llm")] == [
        f"{cache_key(make_request())}.json"
    ]


def test_a_hit_answers_from_disk_and_is_marked_as_cached(tmp_path: Path) -> None:
    inner = FakeChatClient("Una respuesta.")
    client = CachedChatClient(inner, tmp_path)
    first = client.complete(make_request())

    second = client.complete(make_request())

    assert len(inner.calls) == 1
    assert second.cached is True
    assert second == first.model_copy(update={"cached": True})


def test_the_cache_outlives_the_client_that_filled_it(tmp_path: Path) -> None:
    CachedChatClient(FakeChatClient("primera"), tmp_path).complete(make_request())
    inner = FakeChatClient("segunda")

    result = CachedChatClient(inner, tmp_path).complete(make_request())

    assert result.text == "primera"
    assert result.cached is True
    assert inner.calls == []


@pytest.mark.parametrize(
    "overrides",
    [
        {"model": "vendor/other"},
        {"temperature": 0.7},
        {"max_tokens": 10},
        {"seed": 8},
        {"seed": None},
        {"response_format": {"type": "json_object"}},
        {"messages": (ChatMessage(role="user", content="Otra pregunta"),)},
        {
            "messages": (
                ChatMessage(role="system", content="Sistema"),
                ChatMessage(role="user", content="¿Qué color es éste?"),
            )
        },
    ],
)
def test_any_difference_in_the_request_is_a_different_entry(
    tmp_path: Path, overrides: dict[str, object]
) -> None:
    inner = FakeChatClient()
    client = CachedChatClient(inner, tmp_path)

    client.complete(make_request())
    result = client.complete(make_request(**overrides))

    assert result.cached is False
    assert len(inner.calls) == 2
    assert cache_key(make_request()) != cache_key(make_request(**overrides))


def test_the_key_is_the_sha256_of_the_request_and_is_stable() -> None:
    key = cache_key(make_request())

    assert len(key) == 64
    assert set(key) <= set("0123456789abcdef")
    assert key == cache_key(make_request())


def test_a_failed_call_is_not_cached(tmp_path: Path) -> None:
    def fail(request: ChatRequest) -> str:
        raise LLMError("model unavailable")

    client = CachedChatClient(FakeChatClient(fail), tmp_path)

    with pytest.raises(LLMError, match="model unavailable"):
        client.complete(make_request())
    assert cache_files(tmp_path) == []


@pytest.mark.parametrize("text", ["", "  \n"])
def test_an_empty_answer_is_not_cached(tmp_path: Path, text: str) -> None:
    inner = FakeChatClient(text)
    client = CachedChatClient(inner, tmp_path)

    client.complete(make_request())
    client.complete(make_request())

    assert len(inner.calls) == 2
    assert cache_files(tmp_path) == []


def test_an_answer_cut_at_the_token_limit_is_not_cached(tmp_path: Path) -> None:
    class CuttingClient:
        def __init__(self) -> None:
            self.calls = 0

        def complete(self, request: ChatRequest) -> ChatResult:
            self.calls += 1
            return ChatResult(text="Una respuesta cort", model="m", finish_reason="length")

    inner = CuttingClient()
    client = CachedChatClient(inner, tmp_path)

    client.complete(make_request())
    client.complete(make_request())

    assert inner.calls == 2
    assert cache_files(tmp_path) == []


@pytest.mark.parametrize("content", ["not json", "[]", '{"result": {"text": 3}}'])
def test_a_damaged_entry_counts_as_a_miss_and_is_rewritten(tmp_path: Path, content: str) -> None:
    entry = tmp_path / f"{cache_key(make_request())}.json"
    entry.write_text(content, encoding="utf-8")
    inner = FakeChatClient("respuesta nueva")
    client = CachedChatClient(inner, tmp_path)

    first = client.complete(make_request())
    second = client.complete(make_request())

    assert first.text == "respuesta nueva"
    assert first.cached is False
    assert second.cached is True
    assert len(inner.calls) == 1


def test_an_entry_holds_the_request_and_the_result_as_readable_utf8(tmp_path: Path) -> None:
    client = CachedChatClient(FakeChatClient("Una canción añeja, ¿sí?"), tmp_path)

    client.complete(make_request())

    (entry,) = cache_files(tmp_path)
    text = entry.read_text(encoding="utf-8")
    assert "canción añeja" in text
    stored = json.loads(text)
    assert stored["request"] == make_request().model_dump(mode="json")
    assert ChatResult.model_validate(stored["result"]).text == "Una canción añeja, ¿sí?"


def test_no_temporary_file_is_left_behind(tmp_path: Path) -> None:
    CachedChatClient(FakeChatClient(), tmp_path).complete(make_request())

    assert [path.suffix for path in tmp_path.iterdir()] == [".json"]


def test_is_usable_wherever_a_chat_client_is_expected(tmp_path: Path) -> None:
    client: ChatClient = CachedChatClient(FakeChatClient(), tmp_path)

    assert client.complete(make_request()).text == "ok"


def test_a_reply_the_caller_does_not_accept_is_not_stored(tmp_path: Path) -> None:
    replies = iter(["prosa sin veredicto", '{"grade": "correcta"}'])
    inner = FakeChatClient(lambda request: next(replies))
    client = CachedChatClient(inner, tmp_path, accept=lambda result: result.text.startswith("{"))

    first = client.complete(make_request())
    second = client.complete(make_request())
    third = client.complete(make_request())

    assert (first.text, second.text) == ("prosa sin veredicto", '{"grade": "correcta"}')
    assert third.cached is True
    assert len(inner.calls) == 2


def test_a_cache_that_cannot_be_written_does_not_lose_the_answer(tmp_path: Path) -> None:
    blocker = tmp_path / "not-a-directory"
    blocker.write_text("x", encoding="utf-8")
    client = CachedChatClient(FakeChatClient("Una respuesta."), blocker / "llm")

    assert client.complete(make_request()).text == "Una respuesta."
