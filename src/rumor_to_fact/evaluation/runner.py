"""The evaluation use case: send every case to every model under identical conditions."""

import secrets
import threading
from collections.abc import Callable
from concurrent.futures import ThreadPoolExecutor
from dataclasses import dataclass
from datetime import UTC, datetime
from typing import Any

from rumor_to_fact.domain import Case, ModelSpec, ResultRow
from rumor_to_fact.llm.base import ChatClient, ChatMessage, ChatRequest, ChatResult, LLMError
from rumor_to_fact.settings import EvaluationConfig
from rumor_to_fact.storage.raw_log import RawLog

MAX_WORKERS = 4
ERROR_PREFIX = "[ERROR: "
EMPTY_RESPONSE = "empty response"


@dataclass(frozen=True)
class _Call:
    """One planned request: a case sent to a model for the n-th time."""

    model: ModelSpec
    case: Case
    repetition: int
    request: ChatRequest


class _Recorder:
    """Writes the raw record of each finished call and reports progress, one call at a time."""

    def __init__(
        self,
        run_id: str,
        total: int,
        raw_log: RawLog | None,
        on_progress: Callable[[int, int], None] | None,
    ) -> None:
        self._run_id = run_id
        self._total = total
        self._raw_log = raw_log
        self._on_progress = on_progress
        self._done = 0
        self._lock = threading.Lock()

    def record(self, call: _Call, result: ChatResult | None, error: str | None) -> None:
        with self._lock:
            if self._raw_log is not None:
                self._raw_log.append(_raw_record(self._run_id, call, result, error))
            self._done += 1
            if self._on_progress is not None:
                self._on_progress(self._done, self._total)


def run_evaluation(
    cases: list[Case],
    config: EvaluationConfig,
    client: ChatClient,
    *,
    system_prompt: str,
    run_id: str,
    raw_log: RawLog | None = None,
    on_progress: Callable[[int, int], None] | None = None,
    max_workers: int = 1,
) -> list[ResultRow]:
    """Send every case to every configured model and return one row per call.

    The comparison is fair by construction: every model receives the same messages (the
    shared system prompt plus the case input) and the same sampling parameters. When the
    config asks for several repetitions, repetition ``n`` uses ``seed + n - 1`` for every
    model, so the repetitions are distinct requests and still identical across models.

    A call that fails or returns no text does not stop the run: its row holds an explicit
    ``[ERROR: ...]`` marker instead of an answer (see ``is_error_answer``).

    Args:
        cases: The test cases, in the order they are sent.
        config: The evaluated models and the shared parameters.
        client: The chat client that answers the requests.
        system_prompt: The system message shared by every request.
        run_id: Identifier stored in each row and each raw record.
        raw_log: Where to append one raw record per call, as soon as it finishes.
        on_progress: Called after each call with the calls finished and the total.
        max_workers: Calls in flight at once; 1 (the default) runs them one after another.

    Returns:
        The rows ordered by model (config order), case (given order) and repetition.

    Raises:
        ValueError: If ``max_workers`` is not between 1 and ``MAX_WORKERS``.
    """
    if not 1 <= max_workers <= MAX_WORKERS:
        raise ValueError(f"max_workers must be between 1 and {MAX_WORKERS}, got {max_workers}")
    calls = _plan(cases, config, system_prompt)
    recorder = _Recorder(run_id, len(calls), raw_log, on_progress)

    def execute(call: _Call) -> ResultRow:
        return _execute(call, client, recorder, run_id)

    if max_workers == 1:
        return [execute(call) for call in calls]
    with ThreadPoolExecutor(max_workers=max_workers) as pool:
        return list(pool.map(execute, calls))


def build_messages(system_prompt: str, case: Case) -> tuple[ChatMessage, ...]:
    """Return the messages every model receives for ``case``."""
    return (
        ChatMessage(role="system", content=system_prompt),
        ChatMessage(role="user", content=case.entrada),
    )


def is_error_answer(respuesta: str) -> bool:
    """Tell whether an answer cell holds an error marker instead of a model answer."""
    return respuesta.startswith(ERROR_PREFIX)


def new_run_id(now: datetime | None = None) -> str:
    """Return a run id that sorts by time: a UTC timestamp plus a short random suffix."""
    moment = now if now is not None else datetime.now(UTC)
    return f"{moment.astimezone(UTC):%Y%m%dT%H%M%SZ}-{secrets.token_hex(2)}"


def _plan(cases: list[Case], config: EvaluationConfig, system_prompt: str) -> list[_Call]:
    params = config.params
    return [
        _Call(
            model=model,
            case=case,
            repetition=repetition,
            request=ChatRequest(
                model=model.id,
                messages=build_messages(system_prompt, case),
                temperature=params.temperature,
                max_tokens=params.max_tokens,
                seed=None if params.seed is None else params.seed + repetition - 1,
            ),
        )
        for model in config.models
        for case in cases
        for repetition in range(1, params.repetitions + 1)
    ]


def _execute(call: _Call, client: ChatClient, recorder: _Recorder, run_id: str) -> ResultRow:
    result, error = _ask(client, call.request)
    recorder.record(call, result, error)
    return ResultRow(
        id=call.case.id,
        modelo=call.model.id,
        tipo_modelo=call.model.kind.value,
        repeticion=call.repetition,
        respuesta=_answer_cell(result.text if result is not None else "", error),
        ejecucion=run_id,
    )


def _ask(client: ChatClient, request: ChatRequest) -> tuple[ChatResult | None, str | None]:
    """Return the result and, when the call failed or came back empty, the reason."""
    try:
        result = client.complete(request)
    except LLMError as failure:
        return None, str(failure)
    return result, None if result.text.strip() else EMPTY_RESPONSE


def _answer_cell(text: str, error: str | None) -> str:
    """Return the answer as stored in the results file, or a one-line error marker."""
    if error is None:
        return text.strip()
    return f"{ERROR_PREFIX}{' '.join(error.split())}]"


def _raw_record(
    run_id: str, call: _Call, result: ChatResult | None, error: str | None
) -> dict[str, Any]:
    record: dict[str, Any] = {
        "run_id": run_id,
        "timestamp": datetime.now(UTC).isoformat(timespec="seconds"),
        "model": call.model.id,
        "case_id": call.case.id,
        "repetition": call.repetition,
        "request": call.request.model_dump(mode="json"),
        "response_text": None,
        "error": error,
    }
    if result is not None:
        record.update(
            response_text=result.text,
            served_model=result.model,
            provider=result.provider,
            usage={
                "prompt_tokens": result.prompt_tokens,
                "completion_tokens": result.completion_tokens,
                "cost_usd": result.cost_usd,
            },
            latency_ms=result.latency_ms,
            cached=result.cached,
            response=result.raw,
        )
    return record
