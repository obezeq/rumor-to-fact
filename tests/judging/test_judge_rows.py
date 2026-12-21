import json
from pathlib import Path

import pytest

from rumor_to_fact.domain import Case, Grade, ResultRow
from rumor_to_fact.judging.judge import (
    FAILED_MARKER,
    UNPARSED_MARKER,
    judge_rows,
    rows_to_judge,
)
from rumor_to_fact.judging.prompts import build_judge_messages, verdict_response_format
from rumor_to_fact.llm.base import ChatRequest, LLMError
from rumor_to_fact.llm.fake import FakeChatClient
from rumor_to_fact.settings import JudgeConfig
from rumor_to_fact.storage.raw_log import RawLog

JUDGE = JudgeConfig(model="judge-vendor/judge-model", prompt_version="v1", max_tokens=321)
CORRECT = '{"grade": "correcta", "reason": "Cumple el criterio."}'


def make_case(case_id: int = 1) -> Case:
    return Case(
        id=case_id,
        entrada=f"Entrada de prueba {case_id}",
        respuesta_esperada=f"Respuesta esperada de prueba {case_id}",
        criterio=f"Criterio de prueba {case_id}",
        fenomeno="fenómeno de prueba",
    )


def make_row(case_id: int = 1, modelo: str = "acme/zeta-9000", **fields: object) -> ResultRow:
    values: dict[str, object] = {
        "id": case_id,
        "modelo": modelo,
        "tipo_modelo": "kind-sentinel",
        "respuesta": f"Respuesta del modelo al caso {case_id}",
        "ejecucion": "run-sentinel",
        **fields,
    }
    return ResultRow.model_validate(values)


def test_fills_the_judge_columns_of_a_row() -> None:
    judged = judge_rows([make_row()], [make_case()], FakeChatClient(CORRECT), JUDGE)

    assert judged[0].correccion_juez is Grade.CORRECT
    assert judged[0].justificacion_juez == "Cumple el criterio."


def test_asks_the_configured_judge_with_its_prompt_and_parameters() -> None:
    client = FakeChatClient(CORRECT)
    row, case = make_row(), make_case()

    judge_rows([row], [case], client, JUDGE)

    assert client.calls == [
        ChatRequest(
            model="judge-vendor/judge-model",
            messages=build_judge_messages(case, row.respuesta, "v1"),
            temperature=0.0,
            max_tokens=321,
            response_format=verdict_response_format("v1"),
        )
    ]


def test_the_prompt_variant_comes_from_the_judge_config() -> None:
    client = FakeChatClient(CORRECT)
    row, case = make_row(), make_case()

    judge_rows([row], [case], client, JUDGE.model_copy(update={"prompt_version": "v2"}))

    assert client.calls[0].messages == build_judge_messages(case, row.respuesta, "v2")
    assert client.calls[0].response_format == verdict_response_format("v2")


def test_the_judge_is_never_told_which_model_or_run_wrote_the_answer() -> None:
    client = FakeChatClient(CORRECT)
    row = make_row(correccion=Grade.PARTIAL, justificacion="nota-humana-sentinel")

    judge_rows([row], [make_case()], client, JUDGE)

    sent = json.dumps(client.calls[0].model_dump(mode="json"), ensure_ascii=False)
    for hidden in ("acme/zeta-9000", "zeta", "kind-sentinel", "run-sentinel", "nota-humana"):
        assert hidden not in sent
    assert Grade.PARTIAL.value not in client.calls[0].messages[1].content


def test_by_default_only_rows_without_a_judge_grade_are_judged() -> None:
    client = FakeChatClient(CORRECT)
    already = make_row(1, correccion_juez=Grade.INCORRECT, justificacion_juez="Ya juzgada.")
    missing = make_row(2)

    judged = judge_rows([already, missing], [make_case(1), make_case(2)], client, JUDGE)

    assert len(client.calls) == 1
    assert judged[0] == already
    assert judged[1].correccion_juez is Grade.CORRECT


def test_every_row_is_judged_again_when_asked() -> None:
    client = FakeChatClient(CORRECT)
    already = make_row(1, correccion_juez=Grade.INCORRECT, justificacion_juez="Ya juzgada.")

    judged = judge_rows(
        [already, make_row(2)], [make_case(1), make_case(2)], client, JUDGE, only_missing=False
    )

    assert len(client.calls) == 2
    assert [row.correccion_juez for row in judged] == [Grade.CORRECT, Grade.CORRECT]
    assert judged[0].justificacion_juez == "Cumple el criterio."


@pytest.mark.parametrize("only_missing", [True, False])
def test_rows_whose_answer_is_an_error_marker_are_skipped(only_missing: bool) -> None:
    client = FakeChatClient(CORRECT)
    failed = make_row(respuesta="[ERROR: the model did not answer]")

    judged = judge_rows([failed], [make_case()], client, JUDGE, only_missing=only_missing)

    assert client.calls == []
    assert judged == [failed]


def test_rows_whose_case_is_unknown_are_skipped() -> None:
    client = FakeChatClient(CORRECT)
    orphan = make_row(case_id=99)

    judged = judge_rows([orphan, make_row(1)], [make_case(1)], client, JUDGE)

    assert len(client.calls) == 1
    assert judged[0] == orphan
    assert judged[1].correccion_juez is Grade.CORRECT


@pytest.mark.parametrize(
    "reply",
    [
        "I think the answer is fine.",
        '{"grade": "correct", "reason": "English label"}',
        '{"analysis": "1. Pide azul.", "grade": "correcta", "reason": "trunca',
        "",
    ],
)
def test_an_unreadable_verdict_is_recorded_as_unparsed_and_never_as_a_grade(reply: str) -> None:
    judged = judge_rows([make_row()], [make_case()], FakeChatClient(reply), JUDGE)

    assert judged[0].correccion_juez is None
    assert judged[0].justificacion_juez.startswith(UNPARSED_MARKER)
    assert UNPARSED_MARKER == "[UNPARSED]"


def test_the_unparsed_note_keeps_a_one_line_excerpt_of_what_the_judge_said() -> None:
    reply = "Primera línea.\nSegunda línea. " + "x" * 1000

    judged = judge_rows([make_row()], [make_case()], FakeChatClient(reply), JUDGE)

    note = judged[0].justificacion_juez
    assert note.startswith("[UNPARSED] Primera línea. Segunda línea. xxx")
    assert "\n" not in note
    assert len(note) < 400


def test_judging_again_replaces_an_old_grade_that_can_no_longer_be_read() -> None:
    old = make_row(correccion_juez=Grade.CORRECT, justificacion_juez="Antigua.")

    judged = judge_rows(
        [old], [make_case()], FakeChatClient("no JSON here"), JUDGE, only_missing=False
    )

    assert judged[0].correccion_juez is None
    assert judged[0].justificacion_juez.startswith(UNPARSED_MARKER)


def test_an_unparsed_row_is_tried_again_on_the_next_run() -> None:
    first = judge_rows([make_row()], [make_case()], FakeChatClient("no JSON here"), JUDGE)

    second = judge_rows(first, [make_case()], FakeChatClient(CORRECT), JUDGE)

    assert second[0].correccion_juez is Grade.CORRECT
    assert second[0].justificacion_juez == "Cumple el criterio."


def test_the_human_columns_are_never_touched() -> None:
    graded = make_row(1, correccion=Grade.PARTIAL, justificacion="Mi nota, con «comillas».")
    ungraded = make_row(2)

    judged = judge_rows(
        [graded, ungraded],
        [make_case(1), make_case(2)],
        FakeChatClient('{"grade": "incorrecta", "reason": "No cumple."}'),
        JUDGE,
        only_missing=False,
    )

    assert [(row.correccion, row.justificacion) for row in judged] == [
        (Grade.PARTIAL, "Mi nota, con «comillas»."),
        (None, ""),
    ]
    assert [row.correccion_juez for row in judged] == [Grade.INCORRECT, Grade.INCORRECT]


def test_the_rows_passed_in_are_not_modified() -> None:
    rows = [make_row(1), make_row(2)]
    before = [row.model_copy() for row in rows]

    judged = judge_rows(rows, [make_case(1), make_case(2)], FakeChatClient(CORRECT), JUDGE)

    assert rows == before
    assert all(new is not old for new, old in zip(judged, rows, strict=True))


def test_keeps_the_order_and_the_other_columns_of_every_row() -> None:
    rows = [make_row(2, modelo="b/model", repeticion=2), make_row(1, modelo="a/model")]

    judged = judge_rows(rows, [make_case(1), make_case(2)], FakeChatClient(CORRECT), JUDGE)

    assert [(row.id, row.modelo, row.repeticion) for row in judged] == [
        (2, "b/model", 2),
        (1, "a/model", 1),
    ]
    assert [row.respuesta for row in judged] == [row.respuesta for row in rows]
    assert [row.ejecucion for row in judged] == ["run-sentinel", "run-sentinel"]


def test_a_failed_judge_call_is_recorded_and_the_other_rows_are_still_judged() -> None:
    def reply(request: ChatRequest) -> str:
        if "caso 1" in request.messages[1].content:
            raise LLMError("provider\nunavailable")
        return CORRECT

    judged = judge_rows(
        [make_row(1), make_row(2)], [make_case(1), make_case(2)], FakeChatClient(reply), JUDGE
    )

    assert judged[0].correccion_juez is None
    assert judged[0].justificacion_juez == f"{FAILED_MARKER} provider unavailable"
    assert FAILED_MARKER == "[ERROR]"
    assert judged[1].correccion_juez is Grade.CORRECT


def test_falls_back_to_a_plain_request_when_structured_output_is_refused() -> None:
    def reply(request: ChatRequest) -> str:
        if request.response_format is not None:
            raise LLMError("response_format is not supported by this model", status=400)
        return CORRECT

    client = FakeChatClient(reply)

    judged = judge_rows([make_row(1), make_row(2)], [make_case(1), make_case(2)], client, JUDGE)

    assert [row.correccion_juez for row in judged] == [Grade.CORRECT, Grade.CORRECT]
    assert [call.response_format is not None for call in client.calls] == [True, False, False]


def test_keeps_asking_for_structured_output_while_the_plain_request_fails_too() -> None:
    def fail(request: ChatRequest) -> str:
        raise LLMError("structured outputs are not supported", status=422)

    client = FakeChatClient(fail)

    judge_rows([make_row(1), make_row(2)], [make_case(1), make_case(2)], client, JUDGE)

    assert [call.response_format is not None for call in client.calls] == [
        True,
        False,
        True,
        False,
    ]


@pytest.mark.parametrize(
    "failure",
    [
        LLMError("OpenRouter request failed after 4 attempts: HTTP 429", status=429),
        LLMError("OpenRouter rejected the request (HTTP 401: no auth)", status=401),
        LLMError("OpenRouter rejected the request (HTTP 400: bad messages)", status=400),
        LLMError("network error mentioning response_format"),
    ],
)
def test_any_other_failure_fails_the_row_and_keeps_structured_output_on(
    failure: LLMError,
) -> None:
    calls: list[ChatRequest] = []

    def reply(request: ChatRequest) -> str:
        calls.append(request)
        if len(calls) == 1:
            raise failure
        return CORRECT

    rows = [make_row(1), make_row(2), make_row(3)]
    cases = [make_case(1), make_case(2), make_case(3)]

    judged = judge_rows(rows, cases, FakeChatClient(reply), JUDGE)

    assert [call.response_format is not None for call in calls] == [True, True, True]
    assert judged[0].correccion_juez is None
    assert judged[0].justificacion_juez.startswith(FAILED_MARKER)
    assert [row.correccion_juez for row in judged[1:]] == [Grade.CORRECT, Grade.CORRECT]


def test_an_unexpected_exception_fails_the_row_and_the_others_are_still_judged() -> None:
    def reply(request: ChatRequest) -> str:
        if "caso 1" in request.messages[1].content:
            raise PermissionError("/home/someone/.cache/llm")
        return CORRECT

    judged = judge_rows(
        [make_row(1), make_row(2)], [make_case(1), make_case(2)], FakeChatClient(reply), JUDGE
    )

    assert judged[0].justificacion_juez == f"{FAILED_MARKER} unexpected PermissionError"
    assert judged[1].correccion_juez is Grade.CORRECT


def test_a_dry_run_placeholder_is_never_sent_to_the_judge() -> None:
    client = FakeChatClient(CORRECT)
    placeholder = make_row(respuesta="[DRY RUN] No request was sent to the model.")

    judged = judge_rows([placeholder], [make_case()], client, JUDGE, only_missing=False)

    assert client.calls == []
    assert judged == [placeholder]


def test_each_judged_row_is_handed_over_at_once() -> None:
    seen: list[ResultRow] = []
    rows = [make_row(1, correccion_juez=Grade.PARTIAL), make_row(2), make_row(3)]
    cases = [make_case(1), make_case(2), make_case(3)]

    judged = judge_rows(rows, cases, FakeChatClient(CORRECT), JUDGE, on_judged=seen.append)

    assert seen == judged[1:]


def test_every_exchange_is_appended_to_the_raw_log(tmp_path: Path) -> None:
    replies = iter(['{"analysis": "Paso 1.", "grade": "correcta", "reason": "Cumple."}', "prosa"])
    log = RawLog(tmp_path / "judge-run-9.jsonl")
    rows = [make_row(1, modelo="acme/zeta-9000"), make_row(2)]

    judge_rows(
        rows,
        [make_case(1), make_case(2)],
        FakeChatClient(lambda request: next(replies)),
        JUDGE,
        raw_log=log,
        run_id="run-9",
    )

    first, second = (json.loads(line) for line in log.path.read_text("utf-8").splitlines())
    assert first["run_id"] == "run-9"
    assert first["model"] == JUDGE.model
    assert (first["case_id"], first["answer_model"], first["repetition"]) == (
        1,
        "acme/zeta-9000",
        1,
    )
    assert first["prompt_version"] == "v1"
    assert first["request"]["messages"][1]["content"].count("Respuesta del modelo al caso 1") == 1
    assert "Paso 1." in first["response_text"]
    assert (first["outcome"], first["grade"], first["error"]) == ("graded", "correcta", None)
    assert (second["outcome"], second["grade"]) == ("unparsed", None)


def test_a_failed_exchange_is_logged_with_its_error(tmp_path: Path) -> None:
    def fail(request: ChatRequest) -> str:
        raise LLMError("provider unavailable", status=503)

    log = RawLog(tmp_path / "judge-run-9.jsonl")

    judge_rows([make_row()], [make_case()], FakeChatClient(fail), JUDGE, raw_log=log, run_id="r")

    (record,) = (json.loads(line) for line in log.path.read_text("utf-8").splitlines())
    assert (record["outcome"], record["error"]) == ("failed", "provider unavailable")
    assert record["response_text"] is None


def test_reports_progress_after_each_judged_row() -> None:
    seen: list[tuple[int, int]] = []
    rows = [make_row(1), make_row(2, respuesta="[ERROR: timeout]"), make_row(3)]
    cases = [make_case(1), make_case(2), make_case(3)]

    judge_rows(
        rows,
        cases,
        FakeChatClient(CORRECT),
        JUDGE,
        on_progress=lambda done, total: seen.append((done, total)),
    )

    assert seen == [(1, 2), (2, 2)]


def test_no_rows_means_no_calls() -> None:
    client = FakeChatClient(CORRECT)

    assert judge_rows([], [], client, JUDGE) == []
    assert client.calls == []


def test_rows_to_judge_lists_what_a_run_would_send() -> None:
    judged = make_row(1, correccion_juez=Grade.CORRECT)
    failed = make_row(2, respuesta="[ERROR: timeout]")
    orphan = make_row(99)
    pending = make_row(3)
    rows = [judged, failed, orphan, pending]
    cases = [make_case(1), make_case(2), make_case(3)]

    assert rows_to_judge(rows, cases) == [pending]
    assert rows_to_judge(rows, cases, only_missing=False) == [judged, pending]
