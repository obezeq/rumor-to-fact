import json
import re
import threading
from datetime import UTC, datetime
from pathlib import Path
from typing import Any

import pytest

from rumor_to_fact.domain import (
    Case,
    ModelKind,
    ModelSpec,
    ResultRow,
    RunParams,
    is_error_answer,
)
from rumor_to_fact.evaluation.runner import (
    MAX_WORKERS,
    build_messages,
    new_run_id,
    run_evaluation,
)
from rumor_to_fact.llm.base import ChatMessage, ChatRequest, ChatResult, LLMError
from rumor_to_fact.llm.fake import FakeChatClient
from rumor_to_fact.settings import EvaluationConfig, JudgeConfig
from rumor_to_fact.storage.raw_log import RawLog

SYSTEM_PROMPT = "Responde en español."
LARGE = ModelSpec(
    id="vendor/large", label="Large", kind=ModelKind.LARGE_COMMERCIAL, vendor="Vendor", region="USA"
)
SMALL = ModelSpec(
    id="other/small", label="Small", kind=ModelKind.SMALL, vendor="Other", region="Europe"
)
CASES = [
    Case(id=1, entrada="Primera entrada", respuesta_esperada="-", criterio="-", fenomeno="demo"),
    Case(id=2, entrada="Segunda «entrada»", respuesta_esperada="-", criterio="-", fenomeno="demo"),
]


def make_config(repetitions: int = 1, seed: int | None = 7) -> EvaluationConfig:
    return EvaluationConfig(
        system_prompt_file=Path("unused.txt"),
        params=RunParams(temperature=0.0, max_tokens=700, seed=seed, repetitions=repetitions),
        models=[LARGE, SMALL],
        judge=JudgeConfig(model="third/judge"),
    )


def echo(request: ChatRequest) -> str:
    return f"{request.model} <- {request.messages[-1].content}"


def run(
    client: FakeChatClient, config: EvaluationConfig | None = None, **options: Any
) -> list[ResultRow]:
    return run_evaluation(
        CASES,
        config or make_config(),
        client,
        system_prompt=SYSTEM_PROMPT,
        run_id="run-1",
        **options,
    )


def read_records(path: Path) -> list[dict[str, Any]]:
    return [json.loads(line) for line in path.read_text(encoding="utf-8").splitlines()]


def test_runs_every_case_on_every_model_in_a_stable_order() -> None:
    rows = run(FakeChatClient(echo))

    assert [(row.modelo, row.id, row.repeticion) for row in rows] == [
        ("vendor/large", 1, 1),
        ("vendor/large", 2, 1),
        ("other/small", 1, 1),
        ("other/small", 2, 1),
    ]


def test_a_row_carries_the_answer_the_model_kind_and_the_run_id() -> None:
    first = run(FakeChatClient(echo))[0]

    assert first.respuesta == "vendor/large <- Primera entrada"
    assert first.tipo_modelo == "large_commercial"
    assert first.ejecucion == "run-1"
    assert first.correccion is None
    assert first.correccion_juez is None


def test_the_messages_are_the_system_prompt_and_the_case_input() -> None:
    assert build_messages(SYSTEM_PROMPT, CASES[1]) == (
        ChatMessage(role="system", content="Responde en español."),
        ChatMessage(role="user", content="Segunda «entrada»"),
    )


def test_every_model_gets_the_same_messages_and_parameters() -> None:
    client = FakeChatClient(echo)

    run(client, make_config(repetitions=2))

    def without_model(request: ChatRequest) -> dict[str, Any]:
        return request.model_dump(exclude={"model"})

    large = [without_model(call) for call in client.calls if call.model == "vendor/large"]
    small = [without_model(call) for call in client.calls if call.model == "other/small"]
    assert large == small
    assert len(large) == 4
    assert {(call.temperature, call.max_tokens) for call in client.calls} == {(0.0, 700)}
    assert all(call.messages[0].content == SYSTEM_PROMPT for call in client.calls)


def test_repetitions_produce_one_row_each() -> None:
    rows = run(FakeChatClient(echo), make_config(repetitions=3))

    assert len(rows) == 12
    assert [(row.modelo, row.id, row.repeticion) for row in rows[:4]] == [
        ("vendor/large", 1, 1),
        ("vendor/large", 1, 2),
        ("vendor/large", 1, 3),
        ("vendor/large", 2, 1),
    ]


def test_each_repetition_uses_the_next_seed_so_requests_differ() -> None:
    client = FakeChatClient(echo)

    run(client, make_config(repetitions=3))

    assert [call.seed for call in client.calls[:3]] == [7, 8, 9]


def test_without_a_seed_no_seed_is_sent() -> None:
    client = FakeChatClient(echo)

    run(client, make_config(seed=None))

    assert {call.seed for call in client.calls} == {None}


def test_every_request_carries_the_shared_reasoning_and_provider_settings() -> None:
    client = FakeChatClient(echo)
    params = RunParams(reasoning_effort="low", require_parameters=True)

    run(client, make_config().model_copy(update={"params": params}))

    assert {(call.reasoning_effort, call.require_parameters) for call in client.calls} == {
        ("low", True)
    }


def test_the_default_parameters_require_provider_support_and_set_no_reasoning() -> None:
    client = FakeChatClient(echo)

    run(client)

    assert {(call.reasoning_effort, call.require_parameters) for call in client.calls} == {
        (None, True)
    }


def test_a_failing_call_becomes_an_error_row_and_the_run_continues() -> None:
    def reply(request: ChatRequest) -> str:
        if request.model == "vendor/large" and "Primera" in request.messages[-1].content:
            raise LLMError("OpenRouter rejected the request (HTTP 404: no such model)")
        return "bien"

    rows = run(FakeChatClient(reply))

    assert rows[0].respuesta == (
        "[ERROR: OpenRouter rejected the request (HTTP 404: no such model)]"
    )
    assert [row.respuesta for row in rows[1:]] == ["bien", "bien", "bien"]
    assert [is_error_answer(row.respuesta) for row in rows] == [True, False, False, False]


@pytest.mark.parametrize("text", ["", "   \n\t"])
def test_an_empty_answer_becomes_an_error_row(text: str) -> None:
    rows = run(FakeChatClient(text))

    assert {row.respuesta for row in rows} == {"[ERROR: empty response]"}


def test_an_error_marker_is_a_single_line() -> None:
    def fail(request: ChatRequest) -> str:
        raise LLMError("first line\nsecond line")

    rows = run(FakeChatClient(fail))

    assert rows[0].respuesta == "[ERROR: first line second line]"


def test_the_answer_is_stored_without_surrounding_whitespace() -> None:
    rows = run(FakeChatClient("\n  Una respuesta.\nCon dos líneas.  \n"))

    assert rows[0].respuesta == "Una respuesta.\nCon dos líneas."


def test_an_unexpected_exception_becomes_an_error_row_and_the_run_continues() -> None:
    def broken(request: ChatRequest) -> str:
        if request.model == "vendor/large":
            raise PermissionError("cannot write /home/someone/.cache/llm/entry.json")
        return "bien"

    rows = run(FakeChatClient(broken))

    assert [row.respuesta for row in rows] == [
        "[ERROR: unexpected PermissionError]",
        "[ERROR: unexpected PermissionError]",
        "bien",
        "bien",
    ]


def test_an_interruption_is_not_turned_into_an_error_row() -> None:
    def interrupted(request: ChatRequest) -> str:
        raise KeyboardInterrupt

    with pytest.raises(KeyboardInterrupt):
        run(FakeChatClient(interrupted))


class TruncatingClient:
    """Answers with text that the provider cut at the token limit."""

    def complete(self, request: ChatRequest) -> ChatResult:
        return ChatResult(text="Una respuesta cort", model=request.model, finish_reason="length")


def test_a_truncated_answer_is_an_error_row_not_an_answer(tmp_path: Path) -> None:
    log = RawLog(tmp_path / "run-1.jsonl")

    rows = run_evaluation(
        CASES[:1],
        make_config(),
        TruncatingClient(),
        system_prompt="",
        run_id="run-1",
        raw_log=log,
    )

    assert {row.respuesta for row in rows} == {"[ERROR: truncated at max_tokens]"}
    record = read_records(log.path)[0]
    assert record["error"] == "truncated at max_tokens"
    assert record["response_text"] == "Una respuesta cort"
    assert record["finish_reason"] == "length"


def test_an_answer_that_spent_the_whole_limit_on_reasoning_is_reported_as_truncated() -> None:
    class ReasoningOnlyClient:
        """Returns no text because hidden reasoning used up the token limit."""

        def complete(self, request: ChatRequest) -> ChatResult:
            return ChatResult(text="", model=request.model, finish_reason="length")

    rows = run_evaluation(
        CASES[:1], make_config(), ReasoningOnlyClient(), system_prompt="", run_id="run-1"
    )

    assert {row.respuesta for row in rows} == {"[ERROR: truncated at max_tokens]"}


def test_each_finished_row_is_handed_over_at_once() -> None:
    seen: list[ResultRow] = []

    rows = run(FakeChatClient(echo), on_row=seen.append)

    assert seen == rows


def test_no_cases_means_no_calls() -> None:
    client = FakeChatClient()

    rows = run_evaluation([], make_config(), client, system_prompt=SYSTEM_PROMPT, run_id="run-1")

    assert rows == []
    assert client.calls == []


def test_appends_one_raw_record_per_call(tmp_path: Path) -> None:
    log = RawLog(tmp_path / "raw" / "run-1.jsonl")

    run(FakeChatClient(echo), raw_log=log)

    records = read_records(log.path)
    assert len(records) == 4
    first = records[0]
    assert first["run_id"] == "run-1"
    assert first["model"] == "vendor/large"
    assert first["case_id"] == 1
    assert first["repetition"] == 1
    assert first["request"] == {
        "model": "vendor/large",
        "messages": [
            {"role": "system", "content": SYSTEM_PROMPT},
            {"role": "user", "content": "Primera entrada"},
        ],
        "temperature": 0.0,
        "max_tokens": 700,
        "seed": 7,
        "response_format": None,
        "reasoning_effort": None,
        "require_parameters": True,
    }
    assert first["response_text"] == "vendor/large <- Primera entrada"
    assert first["error"] is None
    assert datetime.fromisoformat(first["timestamp"]).tzinfo == UTC


def test_a_raw_record_keeps_the_usage_the_latency_and_the_raw_body(tmp_path: Path) -> None:
    class MeteredClient:
        def complete(self, request: ChatRequest) -> ChatResult:
            return ChatResult(
                text="  respuesta  ",
                model="vendor/large-2026",
                provider="SomeProvider",
                prompt_tokens=21,
                completion_tokens=5,
                cost_usd=0.00014,
                latency_ms=830,
                cached=True,
                raw={"id": "gen-1"},
            )

    log = RawLog(tmp_path / "run-1.jsonl")

    run_evaluation(
        CASES[:1], make_config(), MeteredClient(), system_prompt="", run_id="run-1", raw_log=log
    )

    record = read_records(log.path)[0]
    assert record["response_text"] == "  respuesta  "
    assert record["served_model"] == "vendor/large-2026"
    assert record["provider"] == "SomeProvider"
    assert record["usage"] == {"prompt_tokens": 21, "completion_tokens": 5, "cost_usd": 0.00014}
    assert record["latency_ms"] == 830
    assert record["cached"] is True
    assert record["response"] == {"id": "gen-1"}


def test_a_failed_call_is_logged_with_its_error(tmp_path: Path) -> None:
    def fail(request: ChatRequest) -> str:
        raise LLMError("model unavailable")

    log = RawLog(tmp_path / "run-1.jsonl")

    run(FakeChatClient(fail), raw_log=log)

    record = read_records(log.path)[0]
    assert record["error"] == "model unavailable"
    assert record["response_text"] is None
    assert record["request"]["model"] == "vendor/large"


def test_an_empty_answer_is_logged_as_an_error(tmp_path: Path) -> None:
    log = RawLog(tmp_path / "run-1.jsonl")

    run(FakeChatClient(""), raw_log=log)

    record = read_records(log.path)[0]
    assert record["error"] == "empty response"
    assert record["response_text"] == ""


def test_reports_progress_after_every_call() -> None:
    seen: list[tuple[int, int]] = []

    run(FakeChatClient(echo), on_progress=lambda done, total: seen.append((done, total)))

    assert seen == [(1, 4), (2, 4), (3, 4), (4, 4)]


def test_runs_sequentially_by_default() -> None:
    threads: set[int] = set()

    def reply(request: ChatRequest) -> str:
        threads.add(threading.get_ident())
        return "ok"

    run(FakeChatClient(reply))

    assert threads == {threading.get_ident()}


def test_a_thread_pool_keeps_the_row_order_and_logs_every_call(tmp_path: Path) -> None:
    log = RawLog(tmp_path / "run-1.jsonl")
    seen: list[tuple[int, int]] = []

    rows = run(
        FakeChatClient(echo),
        make_config(repetitions=3),
        raw_log=log,
        on_progress=lambda done, total: seen.append((done, total)),
        max_workers=MAX_WORKERS,
    )

    assert rows == run(FakeChatClient(echo), make_config(repetitions=3))
    assert len(read_records(log.path)) == 12
    assert seen == [(done, 12) for done in range(1, 13)]


@pytest.mark.parametrize("workers", [0, 5])
def test_rejects_a_worker_count_outside_the_allowed_range(workers: int) -> None:
    assert MAX_WORKERS == 4
    with pytest.raises(ValueError, match="max_workers"):
        run(FakeChatClient(), max_workers=workers)


def test_a_run_id_is_a_sortable_utc_timestamp_with_a_random_suffix() -> None:
    moment = datetime(2026, 12, 21, 7, 5, 9, tzinfo=UTC)

    run_id = new_run_id(moment)

    assert re.fullmatch(r"20261221T070509Z-[0-9a-f]{4}", run_id)


def test_a_run_id_defaults_to_the_current_time() -> None:
    assert re.fullmatch(r"\d{8}T\d{6}Z-[0-9a-f]{4}", new_run_id())
