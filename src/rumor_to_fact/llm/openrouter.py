"""OpenRouter adapter for the chat-completion port.

It follows the OpenRouter API reference (``POST /chat/completions``): the answer is
``choices[0].message.content``, usage is always part of the response, and a failure can
arrive either as an HTTP error status or as an ``error`` object inside a 200 response.
"""

import json
import random
import re
import time
from collections.abc import Callable
from typing import Any

import httpx

from rumor_to_fact.llm.base import ChatRequest, ChatResult, LLMError
from rumor_to_fact.redaction import redact, scrub
from rumor_to_fact.settings import Settings

MAX_ATTEMPTS = 4
TIMEOUT_SECONDS = 90.0
MAX_RETRY_AFTER_SECONDS = 60.0

_REQUEST_TIMEOUT_STATUS = 408
_RATE_LIMIT_STATUS = 429
_MAX_DETAIL_LENGTH = 300

# Half of a surrogate pair, such as an emoji cut in two: JSON can carry it, UTF-8 cannot.
_LONE_SURROGATE = re.compile(r"[\ud800-\udfff]")


class _RetryableError(Exception):
    """A failed attempt that is worth repeating: rate limit, server error or timeout."""

    def __init__(
        self, message: str, retry_after: float | None = None, status: int | None = None
    ) -> None:
        super().__init__(message)
        self.retry_after = retry_after
        self.status = status


class OpenRouterClient:
    """A chat client that calls the OpenRouter chat-completions endpoint.

    Rate limits (429), request timeouts (408), server errors (5xx), timeouts and every
    other failure of the HTTP exchange are retried with exponential backoff plus jitter,
    up to ``MAX_ATTEMPTS`` attempts in total. Every other failure is reported at once.

    The text and the raw body of every result are redacted before they are returned, so
    a key echoed by the API cannot reach the cache, the raw log or the results file.
    """

    def __init__(
        self,
        settings: Settings,
        *,
        http_client: httpx.Client | None = None,
        sleep: Callable[[float], None] = time.sleep,
        jitter: Callable[[], float] = random.random,
    ) -> None:
        """Bind the client to the endpoint and the key held in ``settings``.

        Args:
            settings: Source of the API key, the base URL and the optional attribution
                headers. The attribution headers are sent only when they are set.
            http_client: The HTTP client to use; a new one is created when omitted.
            sleep: Waits the given number of seconds between attempts.
            jitter: Returns the random extra wait, in seconds, added to every backoff.

        Raises:
            LLMError: If ``settings`` holds no API key.
        """
        if settings.openrouter_api_key is None:
            raise LLMError(
                "OPENROUTER_API_KEY is not set: copy .env.example to .env and paste your key"
            )
        self._api_key = settings.openrouter_api_key
        self._url = f"{settings.openrouter_base_url.rstrip('/')}/chat/completions"
        self._attribution = _attribution_headers(settings)
        self._http = http_client if http_client is not None else httpx.Client()
        self._sleep = sleep
        self._jitter = jitter

    def complete(self, request: ChatRequest) -> ChatResult:
        """Return the completion for ``request``, retrying transient failures.

        Raises:
            LLMError: If the API rejects the request, keeps failing after ``MAX_ATTEMPTS``
                attempts or answers with a body that holds no completion. The message
                names the cause and never contains the API key or any header.
        """
        payload = _payload(request)
        failure, status = "", None
        for attempt in range(1, MAX_ATTEMPTS + 1):
            try:
                return self._attempt(payload, request.model)
            except _RetryableError as error:
                failure, status = str(error), error.status
                if attempt < MAX_ATTEMPTS:
                    self._sleep(self._wait_before_retry(attempt, error.retry_after))
        raise LLMError(
            f"OpenRouter request failed after {MAX_ATTEMPTS} attempts: {failure}", status=status
        )

    def _attempt(self, payload: dict[str, Any], requested_model: str) -> ChatResult:
        started = time.perf_counter()
        try:
            response = self._http.post(
                self._url, json=payload, headers=self._headers(), timeout=TIMEOUT_SECONDS
            )
        except httpx.TimeoutException:
            raise _RetryableError(f"the request timed out after {TIMEOUT_SECONDS:.0f} s") from None
        except httpx.InvalidURL:
            raise LLMError("the OpenRouter base URL is an invalid URL") from None
        except httpx.HTTPError as error:
            raise _RetryableError(f"network error ({type(error).__name__})") from None
        latency_ms = round((time.perf_counter() - started) * 1000)

        body = _json_object(response)
        self._raise_for_failure(response, body)
        if body is None:
            raise LLMError("OpenRouter returned a malformed response: not a JSON object")
        return _to_result(scrub(body, [self._secret()]), requested_model, latency_ms)

    def _raise_for_failure(self, response: httpx.Response, body: dict[str, Any] | None) -> None:
        """Raise if the HTTP status or an ``error`` object in the body reports a failure."""
        reported = _reported_error(body)
        if reported is None and response.is_success:
            return
        code, detail = reported if reported is not None else (None, "")
        status = code if code is not None else response.status_code
        message = f"HTTP {status}: {self._safe(detail)}" if detail else f"HTTP {status}"
        if not _is_retryable(status):
            raise LLMError(f"OpenRouter rejected the request ({message})", status=status)
        retry_after = _retry_after_seconds(response)
        if retry_after is not None and retry_after > MAX_RETRY_AFTER_SECONDS:
            raise LLMError(
                f"OpenRouter asks to wait {retry_after:.0f} s before retrying ({message})",
                status=status,
            )
        raise _RetryableError(message, retry_after, status)

    def _wait_before_retry(self, attempt: int, retry_after: float | None) -> float:
        backoff = float(2 ** (attempt - 1))
        return (retry_after if retry_after is not None else backoff) + self._jitter()

    def _headers(self) -> dict[str, str]:
        return {
            "Authorization": f"Bearer {self._secret()}",
            **self._attribution,
        }

    def _secret(self) -> str:
        return self._api_key.get_secret_value()

    def _safe(self, detail: str) -> str:
        """Make text sent back by the API safe to show: one line, short, without the key."""
        one_line = " ".join(redact(detail, [self._secret()]).split())
        if len(one_line) <= _MAX_DETAIL_LENGTH:
            return one_line
        return f"{one_line[:_MAX_DETAIL_LENGTH]}..."


def _attribution_headers(settings: Settings) -> dict[str, str]:
    headers: dict[str, str] = {}
    if settings.http_referer:
        headers["HTTP-Referer"] = settings.http_referer
    if settings.app_title:
        headers["X-OpenRouter-Title"] = settings.app_title
    return headers


def _payload(request: ChatRequest) -> dict[str, Any]:
    payload: dict[str, Any] = {
        "model": request.model,
        "messages": [message.model_dump() for message in request.messages],
        "temperature": request.temperature,
        "max_tokens": request.max_tokens,
    }
    if request.seed is not None:
        payload["seed"] = request.seed
    if request.response_format is not None:
        payload["response_format"] = request.response_format
    if request.reasoning_effort is not None:
        payload["reasoning"] = {"effort": request.reasoning_effort}
    if request.require_parameters:
        payload["provider"] = {"require_parameters": True}
    return payload


def _json_object(response: httpx.Response) -> dict[str, Any] | None:
    """Return the body if it is a JSON object, with every text safe to write as UTF-8."""
    try:
        body = response.json()
    except ValueError:
        return None
    if not isinstance(body, dict):
        return None
    text = json.dumps(body, ensure_ascii=False)
    cleaned: dict[str, Any] = json.loads(_LONE_SURROGATE.sub("\N{REPLACEMENT CHARACTER}", text))
    return cleaned


def _reported_error(body: dict[str, Any] | None) -> tuple[int | None, str] | None:
    """Return the code and message of the error object in the body, if there is one.

    OpenRouter reports a failure either at the top level or, when it happens while the
    answer is being generated, on the first choice.
    """
    if body is None:
        return None
    error = body.get("error")
    if not isinstance(error, dict):
        choice = _first_choice(body)
        error = choice.get("error") if choice is not None else None
    if not isinstance(error, dict):
        return None
    code = error.get("code")
    message = error.get("message")
    return (
        code if isinstance(code, int) else None,
        message if isinstance(message, str) else "",
    )


def _is_retryable(status: int) -> bool:
    return status in (_REQUEST_TIMEOUT_STATUS, _RATE_LIMIT_STATUS) or status >= 500


def _retry_after_seconds(response: httpx.Response) -> float | None:
    """Read ``Retry-After`` as a number of seconds; anything else counts as absent."""
    try:
        seconds = float(response.headers.get("Retry-After", ""))
    except ValueError:
        return None
    return seconds if seconds >= 0 else None


def _first_choice(body: dict[str, Any]) -> dict[str, Any] | None:
    choices = body.get("choices")
    if isinstance(choices, list) and choices and isinstance(choices[0], dict):
        return choices[0]
    return None


def _to_result(body: dict[str, Any], requested_model: str, latency_ms: int) -> ChatResult:
    choice = _first_choice(body)
    message = choice.get("message") if choice is not None else None
    content = message.get("content") if isinstance(message, dict) else None
    if not isinstance(message, dict) or not isinstance(content, str | None):
        raise LLMError("OpenRouter returned a malformed response: no message in the first choice")

    usage = body.get("usage")
    usage = usage if isinstance(usage, dict) else {}
    model = body.get("model")
    provider = body.get("provider")
    finish_reason = choice.get("finish_reason") if choice is not None else None
    cost = usage.get("cost")
    return ChatResult(
        text=content or "",
        model=model if isinstance(model, str) else requested_model,
        provider=provider if isinstance(provider, str) else None,
        finish_reason=finish_reason if isinstance(finish_reason, str) else None,
        prompt_tokens=_token_count(usage.get("prompt_tokens")),
        completion_tokens=_token_count(usage.get("completion_tokens")),
        cost_usd=float(cost) if isinstance(cost, int | float) else None,
        latency_ms=latency_ms,
        raw=body,
    )


def _token_count(value: object) -> int:
    return value if isinstance(value, int) else 0
