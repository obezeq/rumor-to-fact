from pathlib import Path

from rumor_to_fact.domain import Case, Grade, ModelKind, ModelSpec, ResultRow, RunParams
from rumor_to_fact.reporting.progress import ProgressItem, progress, render_checklist
from rumor_to_fact.settings import EvaluationConfig, JudgeConfig


def config(models: int = 2, repetitions: int = 1) -> EvaluationConfig:
    return EvaluationConfig(
        system_prompt_file=Path("config/prompts/system.txt"),
        params=RunParams(repetitions=repetitions),
        models=[
            ModelSpec(
                id=f"vendor/model-{index}",
                label=f"Model {index}",
                kind=ModelKind.SMALL,
                vendor="Vendor",
                region="Europe",
            )
            for index in range(1, models + 1)
        ],
        judge=JudgeConfig(model="third/judge"),
    )


def cases(count: int) -> list[Case]:
    return [
        Case(id=index, entrada="e", respuesta_esperada="r", criterio="c", fenomeno="f")
        for index in range(1, count + 1)
    ]


def row(
    case_id: int,
    modelo: str = "vendor/model-1",
    *,
    respuesta: str = "respuesta",
    human: Grade | None = None,
    judge: Grade | None = None,
) -> ResultRow:
    return ResultRow(
        id=case_id,
        modelo=modelo,
        tipo_modelo="small",
        respuesta=respuesta,
        correccion=human,
        correccion_juez=judge,
    )


def test_an_empty_project_has_everything_pending() -> None:
    assert progress([], [], config()) == [
        ProgressItem(label="Cases written", detail="0 of 15 to 20", done=False),
        ProgressItem(label="Responses collected", detail="0 of 0", done=False),
        ProgressItem(label="Human grades", detail="0 of 0", done=False),
        ProgressItem(label="Judge grades", detail="0 of 0", done=False),
    ]


def test_cases_are_done_between_fifteen_and_twenty() -> None:
    assert not progress(cases(14), [], config())[0].done
    assert progress(cases(15), [], config())[0] == ProgressItem(
        label="Cases written", detail="15 of 15 to 20", done=True
    )
    assert progress(cases(20), [], config())[0].done
    assert not progress(cases(21), [], config())[0].done


def test_the_expected_responses_are_cases_times_models_times_repetitions() -> None:
    item = progress(cases(15), [row(1)], config(models=3, repetitions=2))[1]

    assert item == ProgressItem(label="Responses collected", detail="1 of 90", done=False)


def test_responses_are_done_when_every_call_has_an_answer() -> None:
    rows = [row(1, "vendor/model-1"), row(1, "vendor/model-2")]

    item = progress(cases(1), rows, config(models=2))[1]

    assert item == ProgressItem(label="Responses collected", detail="2 of 2", done=True)


def test_failed_calls_are_not_collected_responses() -> None:
    rows = [row(1, "vendor/model-1"), row(1, "vendor/model-2", respuesta="[ERROR: HTTP 500]")]

    item = progress(cases(1), rows, config(models=2))[1]

    assert item == ProgressItem(
        label="Responses collected", detail="1 of 2 (1 failed call)", done=False
    )


def test_grades_are_counted_per_grader() -> None:
    rows = [
        row(1, human=Grade.CORRECT, judge=Grade.CORRECT),
        row(2, human=Grade.PARTIAL),
        row(3),
    ]

    items = progress(cases(3), rows, config(models=1))

    assert items[2] == ProgressItem(label="Human grades", detail="2 of 3", done=False)
    assert items[3] == ProgressItem(label="Judge grades", detail="1 of 3", done=False)


def test_grades_are_done_when_every_row_is_graded() -> None:
    rows = [row(1, human=Grade.CORRECT, judge=Grade.INCORRECT), row(2, human=Grade.INCORRECT)]

    items = progress(cases(2), rows, config(models=1))

    assert items[2].done
    assert not items[3].done


def test_a_failed_call_needs_no_grade() -> None:
    rows = [row(1, human=Grade.CORRECT), row(2, respuesta="[ERROR: timeout]")]

    item = progress(cases(2), rows, config(models=1))[2]

    assert item == ProgressItem(label="Human grades", detail="2 of 2", done=True)


def test_the_checklist_marks_done_and_pending_items() -> None:
    items = [
        ProgressItem(label="Cases written", detail="15 of 15 to 20", done=True),
        ProgressItem(label="Human grades", detail="0 of 30", done=False),
    ]

    assert render_checklist(items) == (
        "- [x] Cases written: 15 of 15 to 20\n- [ ] Human grades: 0 of 30"
    )
