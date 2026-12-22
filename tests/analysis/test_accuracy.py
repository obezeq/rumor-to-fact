import pytest

from rumor_to_fact.analysis.accuracy import (
    ModelAccuracy,
    accuracy_by_model,
    effective_grade,
)
from rumor_to_fact.domain import Case, Grade, ResultRow

C, P, I = Grade.CORRECT, Grade.PARTIAL, Grade.INCORRECT  # noqa: E741


def row(
    case_id: int,
    human: Grade | None = None,
    judge: Grade | None = None,
    *,
    modelo: str = "vendor/model",
    tipo: str = "small",
    respuesta: str = "respuesta",
) -> ResultRow:
    return ResultRow(
        id=case_id,
        modelo=modelo,
        tipo_modelo=tipo,
        respuesta=respuesta,
        correccion=human,
        correccion_juez=judge,
    )


def cases(count: int) -> list[Case]:
    return [
        Case(id=number, entrada="e", respuesta_esperada="r", criterio="c", fenomeno="f")
        for number in range(1, count + 1)
    ]


def test_no_rows_give_no_models() -> None:
    assert accuracy_by_model([], cases(1)) == []


def test_a_single_model_with_the_three_labels() -> None:
    rows = [row(1, C), row(2, C), row(3, P), row(4, I)]

    assert accuracy_by_model(rows, cases(4)) == [
        ModelAccuracy(
            model="vendor/model",
            kind="small",
            expected=4,
            graded=4,
            correct=2,
            partial=1,
            incorrect=1,
            errors=0,
            strict_accuracy=0.5,
            lenient_score=0.625,
        )
    ]


def test_models_are_reported_separately_in_order_of_first_appearance() -> None:
    rows = [
        row(1, C, modelo="b/second", tipo="open_weights"),
        row(1, I, modelo="a/first", tipo="large_commercial"),
        row(2, C, modelo="b/second", tipo="open_weights"),
        row(2, C, modelo="a/first", tipo="large_commercial"),
    ]

    result = accuracy_by_model(rows, cases(2))

    assert [(item.model, item.kind) for item in result] == [
        ("b/second", "open_weights"),
        ("a/first", "large_commercial"),
    ]
    assert [item.strict_accuracy for item in result] == [1.0, 0.5]


def test_ungraded_rows_are_left_out_of_the_scores() -> None:
    rows = [row(1, C), row(2, None), row(3, None)]

    (result,) = accuracy_by_model(rows, cases(3))

    assert (result.expected, result.graded) == (3, 1)
    assert result.strict_accuracy == 1.0


def test_a_model_without_grades_has_no_scores() -> None:
    (result,) = accuracy_by_model([row(1), row(2)], cases(2))

    assert (result.expected, result.graded) == (2, 0)
    assert result.strict_accuracy is None
    assert result.lenient_score is None


def test_the_judge_grades_are_scored_on_request() -> None:
    rows = [row(1, C, I), row(2, C, P), row(3, None, C)]

    (human,) = accuracy_by_model(rows, cases(3), source="human")
    (judge,) = accuracy_by_model(rows, cases(3), source="judge")

    assert (human.graded, human.correct) == (2, 2)
    assert (judge.graded, judge.correct, judge.partial, judge.incorrect) == (3, 1, 1, 1)
    assert judge.strict_accuracy == pytest.approx(1 / 3)
    assert judge.lenient_score == pytest.approx(0.5)


def test_failed_calls_are_left_out_of_the_scores_and_reported_separately() -> None:
    rows = [
        row(1, C),
        row(2, None, respuesta="[ERROR: HTTP 500 after 4 attempts]"),
        row(3, None, respuesta="[ERROR: empty response]"),
    ]

    (result,) = accuracy_by_model(rows, cases(3))

    assert (result.expected, result.graded, result.errors) == (3, 1, 2)
    assert (result.correct, result.incorrect) == (1, 0)
    assert result.strict_accuracy == 1.0
    assert not result.complete


def test_a_failed_call_has_no_grade_whatever_its_grade_columns_hold() -> None:
    failed = row(1, C, I, respuesta="[ERROR: timeout]")

    (result,) = accuracy_by_model([failed], cases(1))

    assert (result.expected, result.graded, result.correct, result.errors) == (1, 0, 0, 1)
    assert result.strict_accuracy is None
    assert effective_grade(failed, "human") is None
    assert effective_grade(failed, "judge") is None


def test_dry_run_placeholders_are_not_answers() -> None:
    rows = [row(1, C, respuesta="[DRY RUN] No request was sent to the model."), row(2, I)]

    (result,) = accuracy_by_model(rows, cases(2))

    assert (result.expected, result.graded, result.incorrect, result.errors) == (2, 1, 1, 0)


@pytest.mark.parametrize(
    ("rows", "complete"),
    [
        pytest.param([row(1, C), row(2, I)], True, id="every case graded"),
        pytest.param([row(1, C), row(2)], False, id="an answer without a grade"),
        pytest.param([row(1, C)], False, id="a case never sent"),
        pytest.param([row(1, C), row(2, respuesta="[ERROR: x]")], False, id="a failed call"),
        pytest.param([row(1, C), row(3, C)], False, id="a case that was removed"),
    ],
)
def test_a_model_is_complete_only_when_every_case_has_a_grade(
    rows: list[ResultRow], complete: bool
) -> None:
    (result,) = accuracy_by_model(rows, cases(2))

    assert result.complete is complete


def test_every_repetition_is_expected() -> None:
    second = row(1, I).model_copy(update={"repeticion": 2})

    (once,) = accuracy_by_model([row(1, C)], cases(1), repetitions=2)
    (twice,) = accuracy_by_model([row(1, C), second], cases(1), repetitions=2)

    assert (once.expected, once.complete) == (2, False)
    assert (twice.expected, twice.complete, twice.strict_accuracy) == (2, True, 0.5)


def test_rows_of_removed_cases_are_not_scored() -> None:
    rows = [row(1, C), row(9, I), row(8, respuesta="[ERROR: timeout]")]

    (result,) = accuracy_by_model(rows, cases(1))

    assert (result.expected, result.graded, result.incorrect, result.errors) == (1, 1, 0, 0)
    assert result.complete


def test_without_cases_nothing_is_complete() -> None:
    (result,) = accuracy_by_model([row(1, C)], [])

    assert (result.expected, result.graded, result.complete) == (0, 0, False)


def test_partial_credit_is_configurable() -> None:
    rows = [row(1, C), row(2, P)]

    (strict,) = accuracy_by_model(rows, cases(2), partial_credit=0.0)
    (generous,) = accuracy_by_model(rows, cases(2), partial_credit=1.0)

    assert strict.lenient_score == 0.5
    assert generous.lenient_score == 1.0


@pytest.mark.parametrize("credit", [-0.1, 1.5])
def test_partial_credit_outside_zero_to_one_is_rejected(credit: float) -> None:
    with pytest.raises(ValueError, match="partial_credit"):
        accuracy_by_model([row(1, C)], cases(1), partial_credit=credit)


def test_effective_grade_reads_the_requested_column() -> None:
    graded = row(1, C, I)

    assert effective_grade(graded, "human") is C
    assert effective_grade(graded, "judge") is I
    assert effective_grade(row(2), "human") is None
