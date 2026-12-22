import json
from collections.abc import Iterator
from typing import Any

import httpx
import pytest
import respx
from pydantic import SecretStr

from rumor_to_fact.llm.base import ChatClient, ChatMessage, ChatRequest, LLMError
from rumor_to_fact.llm.openrouter import MAX_ATTEMPTS, TIMEOUT_SECONDS, OpenRouterClient
from rumor_to_fact.settings import Settings

BASE_URL = "https://openrouter.test/api/v1"
FAKE_KEY = "fake-key-for-tests-only"

REQUEST = ChatRequest(
    model="vendor/model",
    messages=(
        ChatMessage(role="system", content="Responde en español."),
        ChatMessage(role="user", content="¿Qué color es éste?"),
    ),
    temperature=0.0,
    max_tokens=700,
    seed=7,
)


def completion(content: str | None = "Una respuesta.", **extra: Any) -> dict[str, Any]:
    """A successful chat-completion body shaped like the OpenRouter documentation."""
    return {
        "id": "gen-123",
        "object": "chat.completion",
        "created": 1766275200,
        "model": "vendor/model-20261201",
        "provider": "SomeProvider",
        "choices": [
            {
                "index": 0,
                "finish_reason": "stop",
                "native_finish_reason": "stop",
                "message": {"role": "assistant", "content": content},
            }
        ],
        "usage": {
            "prompt_tokens": 21,
            "completion_tokens": 5,
            "total_tokens": 26,
            "cost": 0.00014,
        },
        **extra,
    }


def api_error(code: int, message: str) -> dict[str, Any]:
    return {"error": {"code": code, "message": message}}


def settings(**overrides: Any) -> Settings:
    values: dict[str, Any] = {
        "openrouter_api_key": SecretStr(FAKE_KEY),
        "openrouter_base_url": BASE_URL,
        "http_referer": None,
        "app_title": None,
    }
    return Settings(_env_file=None, **{**values, **overrides})


class Sleeps:
    """Records the requested waits instead of sleeping."""

    def __init__(self) -> None:
        self.waits: list[float] = []

    def __call__(self, seconds: float) -> None:
        self.waits.append(seconds)


@pytest.fixture
def sleeps() -> Sleeps:
    return Sleeps()


@pytest.fixture
def client(sleeps: Sleeps) -> OpenRouterClient:
    return OpenRouterClient(settings(), sleep=sleeps, jitter=lambda: 0.25)


@pytest.fixture
def route() -> Iterator[respx.Route]:
    """The mocked chat-completions endpoint; any other request fails the test."""
    with respx.mock(assert_all_called=False) as router:
        yield router.post(f"{BASE_URL}/chat/completions")


def sent_json(route: respx.Route, index: int = 0) -> dict[str, Any]:
    body: dict[str, Any] = json.loads(route.calls[index].request.content)
    return body


def test_returns_the_text_and_the_bookkeeping_of_a_successful_call(
    client: OpenRouterClient, route: respx.Route
) -> None:
    route.mock(return_value=httpx.Response(200, json=completion()))

    result = client.complete(REQUEST)

    assert result.text == "Una respuesta."
    assert result.model == "vendor/model-20261201"
    assert result.provider == "SomeProvider"
    assert result.prompt_tokens == 21
    assert result.completion_tokens == 5
    assert result.cost_usd == pytest.approx(0.00014)
    assert result.latency_ms >= 0
    assert result.cached is False
    assert result.raw == completion()


def test_sends_the_request_as_the_documented_payload(
    client: OpenRouterClient, route: respx.Route
) -> None:
    route.mock(return_value=httpx.Response(200, json=completion()))

    client.complete(REQUEST)

    assert sent_json(route) == {
        "model": "vendor/model",
        "messages": [
            {"role": "system", "content": "Responde en español."},
            {"role": "user", "content": "¿Qué color es éste?"},
        ],
        "temperature": 0.0,
        "max_tokens": 700,
        "seed": 7,
    }


def test_leaves_out_the_seed_when_there_is_none(
    client: OpenRouterClient, route: respx.Route
) -> None:
    route.mock(return_value=httpx.Response(200, json=completion()))

    client.complete(REQUEST.model_copy(update={"seed": None}))

    assert "seed" not in sent_json(route)


def test_forwards_the_response_format_when_one_is_requested(
    client: OpenRouterClient, route: respx.Route
) -> None:
    route.mock(return_value=httpx.Response(200, json=completion()))

    client.complete(REQUEST.model_copy(update={"response_format": {"type": "json_object"}}))

    assert sent_json(route)["response_format"] == {"type": "json_object"}


def test_authenticates_with_the_key_as_a_bearer_token(
    client: OpenRouterClient, route: respx.Route
) -> None:
    route.mock(return_value=httpx.Response(200, json=completion()))

    client.complete(REQUEST)

    assert route.calls[0].request.headers["Authorization"] == f"Bearer {FAKE_KEY}"


def test_sends_no_attribution_headers_by_default(
    client: OpenRouterClient, route: respx.Route
) -> None:
    route.mock(return_value=httpx.Response(200, json=completion()))

    client.complete(REQUEST)

    headers = route.calls[0].request.headers
    assert "HTTP-Referer" not in headers
    assert "X-OpenRouter-Title" not in headers
    assert "X-Title" not in headers


def test_sends_the_attribution_headers_the_author_opted_into(
    route: respx.Route, sleeps: Sleeps
) -> None:
    route.mock(return_value=httpx.Response(200, json=completion()))
    opted_in = settings(http_referer="https://example.org/project", app_title="Example")

    OpenRouterClient(opted_in, sleep=sleeps).complete(REQUEST)

    headers = route.calls[0].request.headers
    assert headers["HTTP-Referer"] == "https://example.org/project"
    assert headers["X-OpenRouter-Title"] == "Example"


def test_uses_a_ninety_second_timeout(client: OpenRouterClient, route: respx.Route) -> None:
    route.mock(return_value=httpx.Response(200, json=completion()))

    client.complete(REQUEST)

    assert TIMEOUT_SECONDS == 90.0
    assert set(route.calls[0].request.extensions["timeout"].values()) == {90.0}


def test_uses_the_injected_http_client(route: respx.Route, sleeps: Sleeps) -> None:
    route.mock(return_value=httpx.Response(200, json=completion()))
    seen: list[str] = []
    http = httpx.Client(event_hooks={"request": [lambda request: seen.append(str(request.url))]})

    OpenRouterClient(settings(), http_client=http, sleep=sleeps).complete(REQUEST)

    assert seen == [f"{BASE_URL}/chat/completions"]


def test_a_null_content_is_returned_as_an_empty_text(
    client: OpenRouterClient, route: respx.Route
) -> None:
    route.mock(return_value=httpx.Response(200, json=completion(content=None)))

    assert client.complete(REQUEST).text == ""


def test_half_of_an_emoji_becomes_the_replacement_character(
    client: OpenRouterClient, route: respx.Route
) -> None:
    half = chr(0xD83D)
    route.mock(return_value=httpx.Response(200, content=json.dumps(completion(f"Bien {half}. 😀"))))

    result = client.complete(REQUEST)

    assert result.text == "Bien \N{REPLACEMENT CHARACTER}. 😀"
    assert half not in json.dumps(result.raw, ensure_ascii=False)


def test_missing_bookkeeping_falls_back_to_neutral_values(
    client: OpenRouterClient, route: respx.Route
) -> None:
    body = {"choices": [{"message": {"role": "assistant", "content": "Hola."}}]}
    route.mock(return_value=httpx.Response(200, json=body))

    result = client.complete(REQUEST)

    assert result.text == "Hola."
    assert result.model == "vendor/model"
    assert result.provider is None
    assert (result.prompt_tokens, result.completion_tokens) == (0, 0)
    assert result.cost_usd is None


def test_retries_after_a_rate_limit_and_then_succeeds(
    client: OpenRouterClient, route: respx.Route, sleeps: Sleeps
) -> None:
    route.mock(
        side_effect=[
            httpx.Response(429, json=api_error(429, "Rate limit exceeded")),
            httpx.Response(200, json=completion()),
        ]
    )

    result = client.complete(REQUEST)

    assert result.text == "Una respuesta."
    assert route.call_count == 2
    assert sleeps.waits == [1.25]


def test_waits_what_retry_after_asks_plus_jitter(
    client: OpenRouterClient, route: respx.Route, sleeps: Sleeps
) -> None:
    route.mock(
        side_effect=[
            httpx.Response(429, headers={"Retry-After": "7"}, json=api_error(429, "Slow down")),
            httpx.Response(200, json=completion()),
        ]
    )

    client.complete(REQUEST)

    assert sleeps.waits == [7.25]


def test_gives_up_at_once_when_retry_after_is_longer_than_the_cap(
    client: OpenRouterClient, route: respx.Route, sleeps: Sleeps
) -> None:
    route.mock(
        return_value=httpx.Response(
            429, headers={"Retry-After": "3600"}, json=api_error(429, "Daily limit reached")
        )
    )

    with pytest.raises(LLMError, match="3600"):
        client.complete(REQUEST)
    assert route.call_count == 1
    assert sleeps.waits == []


def test_an_unreadable_retry_after_falls_back_to_backoff(
    client: OpenRouterClient, route: respx.Route, sleeps: Sleeps
) -> None:
    route.mock(
        side_effect=[
            httpx.Response(503, headers={"Retry-After": "Mon, 21 Dec 2026 07:28:00 GMT"}),
            httpx.Response(200, json=completion()),
        ]
    )

    client.complete(REQUEST)

    assert sleeps.waits == [1.25]


def test_backs_off_exponentially_between_attempts(
    client: OpenRouterClient, route: respx.Route, sleeps: Sleeps
) -> None:
    route.mock(
        side_effect=[
            httpx.Response(502, json=api_error(502, "Bad gateway")),
            httpx.Response(500, json=api_error(500, "Internal error")),
            httpx.Response(503, json=api_error(503, "No provider available")),
            httpx.Response(200, json=completion()),
        ]
    )

    client.complete(REQUEST)

    assert sleeps.waits == [1.25, 2.25, 4.25]


def test_gives_up_after_four_attempts_on_a_server_error(
    client: OpenRouterClient, route: respx.Route, sleeps: Sleeps
) -> None:
    route.mock(return_value=httpx.Response(500, json=api_error(500, "Internal error")))

    with pytest.raises(LLMError) as raised:
        client.complete(REQUEST)

    assert MAX_ATTEMPTS == 4
    assert route.call_count == 4
    assert len(sleeps.waits) == 3
    assert "after 4 attempts" in str(raised.value)
    assert "HTTP 500: Internal error" in str(raised.value)


def test_retries_a_timeout_and_then_succeeds(
    client: OpenRouterClient, route: respx.Route, sleeps: Sleeps
) -> None:
    route.mock(side_effect=[httpx.ReadTimeout("slow"), httpx.Response(200, json=completion())])

    assert client.complete(REQUEST).text == "Una respuesta."
    assert sleeps.waits == [1.25]


def test_gives_up_after_four_timeouts(
    client: OpenRouterClient, route: respx.Route, sleeps: Sleeps
) -> None:
    route.mock(side_effect=httpx.ConnectTimeout("slow"))

    with pytest.raises(LLMError, match="timed out"):
        client.complete(REQUEST)
    assert route.call_count == 4


def test_retries_a_dropped_connection(
    client: OpenRouterClient, route: respx.Route, sleeps: Sleeps
) -> None:
    route.mock(side_effect=[httpx.ConnectError("refused"), httpx.Response(200, json=completion())])

    assert client.complete(REQUEST).text == "Una respuesta."
    assert route.call_count == 2


def test_a_client_error_is_not_retried(
    client: OpenRouterClient, route: respx.Route, sleeps: Sleeps
) -> None:
    route.mock(return_value=httpx.Response(401, json=api_error(401, "User not found.")))

    with pytest.raises(LLMError, match=r"HTTP 401: User not found\."):
        client.complete(REQUEST)
    assert route.call_count == 1
    assert sleeps.waits == []


def test_a_body_that_is_not_json_is_reported_as_malformed(
    client: OpenRouterClient, route: respx.Route, sleeps: Sleeps
) -> None:
    route.mock(return_value=httpx.Response(200, text="<html>gateway</html>"))

    with pytest.raises(LLMError, match="malformed"):
        client.complete(REQUEST)
    assert route.call_count == 1


@pytest.mark.parametrize(
    "body",
    [
        [],
        {},
        {"choices": []},
        {"choices": ["text"]},
        {"choices": [{"message": None}]},
        {"choices": [{"message": {"content": [{"type": "text", "text": "x"}]}}]},
    ],
)
def test_a_body_without_a_usable_choice_is_reported_as_malformed(
    client: OpenRouterClient, route: respx.Route, body: Any
) -> None:
    route.mock(return_value=httpx.Response(200, json=body))

    with pytest.raises(LLMError, match="malformed"):
        client.complete(REQUEST)


def test_an_error_inside_a_200_body_is_an_error(
    client: OpenRouterClient, route: respx.Route, sleeps: Sleeps
) -> None:
    route.mock(return_value=httpx.Response(200, json=api_error(400, "Model does not exist")))

    with pytest.raises(LLMError, match="HTTP 400: Model does not exist"):
        client.complete(REQUEST)
    assert route.call_count == 1


def test_a_provider_failure_reported_on_the_choice_is_retried(
    client: OpenRouterClient, route: respx.Route, sleeps: Sleeps
) -> None:
    failed = completion(content="")
    failed["choices"][0]["error"] = {"code": 502, "message": "Provider returned error"}
    failed["choices"][0]["finish_reason"] = "error"
    route.mock(
        side_effect=[httpx.Response(200, json=failed), httpx.Response(200, json=completion())]
    )

    assert client.complete(REQUEST).text == "Una respuesta."
    assert sleeps.waits == [1.25]


def test_an_error_without_details_still_names_the_status(
    client: OpenRouterClient, route: respx.Route
) -> None:
    route.mock(return_value=httpx.Response(404, text="not found"))

    with pytest.raises(LLMError, match="HTTP 404"):
        client.complete(REQUEST)


def test_the_key_never_appears_in_an_error_message(
    client: OpenRouterClient, route: respx.Route
) -> None:
    echo = f"Invalid credentials: Bearer {FAKE_KEY}"
    route.mock(return_value=httpx.Response(401, json=api_error(401, echo)))

    with pytest.raises(LLMError) as raised:
        client.complete(REQUEST)

    assert FAKE_KEY not in str(raised.value)
    assert "Authorization" not in str(raised.value)


def test_a_long_api_message_is_shortened_to_one_line(
    client: OpenRouterClient, route: respx.Route
) -> None:
    route.mock(return_value=httpx.Response(400, json=api_error(400, "bad\nrequest " * 200)))

    with pytest.raises(LLMError) as raised:
        client.complete(REQUEST)

    assert "\n" not in str(raised.value)
    assert len(str(raised.value)) < 400


def test_refuses_to_start_without_an_api_key() -> None:
    with pytest.raises(LLMError, match="OPENROUTER_API_KEY"):
        OpenRouterClient(settings(openrouter_api_key=None))


def test_is_usable_wherever_a_chat_client_is_expected(route: respx.Route) -> None:
    route.mock(return_value=httpx.Response(200, json=completion()))
    client: ChatClient = OpenRouterClient(settings())

    assert client.complete(REQUEST).text == "Una respuesta."


def test_asks_the_provider_to_honour_every_parameter_when_required(
    client: OpenRouterClient, route: respx.Route
) -> None:
    route.mock(return_value=httpx.Response(200, json=completion()))

    client.complete(REQUEST.model_copy(update={"require_parameters": True}))

    assert sent_json(route)["provider"] == {"require_parameters": True}


def test_sends_no_provider_preferences_by_default(
    client: OpenRouterClient, route: respx.Route
) -> None:
    route.mock(return_value=httpx.Response(200, json=completion()))

    client.complete(REQUEST)

    assert "provider" not in sent_json(route)
    assert "reasoning" not in sent_json(route)


def test_sends_the_reasoning_effort_when_one_is_set(
    client: OpenRouterClient, route: respx.Route
) -> None:
    route.mock(return_value=httpx.Response(200, json=completion()))

    client.complete(REQUEST.model_copy(update={"reasoning_effort": "low"}))

    assert sent_json(route)["reasoning"] == {"effort": "low"}


def test_carries_the_finish_reason(client: OpenRouterClient, route: respx.Route) -> None:
    body = completion("Una respuesta cortada")
    body["choices"][0]["finish_reason"] = "length"
    route.mock(return_value=httpx.Response(200, json=body))

    assert client.complete(REQUEST).finish_reason == "length"


def test_a_missing_finish_reason_is_none(client: OpenRouterClient, route: respx.Route) -> None:
    body = completion()
    del body["choices"][0]["finish_reason"]
    route.mock(return_value=httpx.Response(200, json=body))

    assert client.complete(REQUEST).finish_reason is None


@pytest.mark.parametrize(
    "failure",
    [httpx.DecodingError("bad gzip"), httpx.TooManyRedirects("loop")],
)
def test_any_other_http_failure_is_retried_and_then_reported(
    client: OpenRouterClient, route: respx.Route, failure: Exception
) -> None:
    route.mock(side_effect=failure)

    with pytest.raises(LLMError, match=type(failure).__name__):
        client.complete(REQUEST)

    assert route.call_count == MAX_ATTEMPTS


def test_an_invalid_url_is_reported_at_once(route: respx.Route, sleeps: Sleeps) -> None:
    route.mock(side_effect=httpx.InvalidURL("no host"))
    client = OpenRouterClient(settings(), sleep=sleeps)

    with pytest.raises(LLMError, match="invalid URL"):
        client.complete(REQUEST)

    assert sleeps.waits == []


def test_a_rejection_carries_its_http_status(client: OpenRouterClient, route: respx.Route) -> None:
    route.mock(return_value=httpx.Response(400, json=api_error(400, "bad response_format")))

    with pytest.raises(LLMError) as raised:
        client.complete(REQUEST)

    assert raised.value.status == 400


def test_a_failure_after_retries_carries_its_last_status(
    client: OpenRouterClient, route: respx.Route
) -> None:
    route.mock(return_value=httpx.Response(429, json=api_error(429, "slow down")))

    with pytest.raises(LLMError) as raised:
        client.complete(REQUEST)

    assert raised.value.status == 429


def test_a_key_echoed_by_the_api_never_reaches_the_result(
    client: OpenRouterClient, route: respx.Route
) -> None:
    echoed = f"Tu clave es {FAKE_KEY} y también sk-or-v1-abcdef0123456789."
    route.mock(return_value=httpx.Response(200, json=completion(echoed, note=f"key={FAKE_KEY}")))

    result = client.complete(REQUEST)

    assert result.text == "Tu clave es [REDACTED] y también [REDACTED]."
    dumped = result.model_dump_json()
    assert FAKE_KEY not in dumped
    assert "sk-or-" not in dumped
