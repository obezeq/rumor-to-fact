import pytest

from rumor_to_fact.analysis.agreement import (
    GRADE_ORDER,
    AgreementReport,
    Disagreement,
    agreement,
    cohen_kappa,
)
from rumor_to_fact.domain import Grade, ResultRow

C, P, I = Grade.CORRECT, Grade.PARTIAL, Grade.INCORRECT  # noqa: E741


def row(
    case_id: int,
    human: Grade | None,
    judge: Grade | None,
    *,
    modelo: str = "vendor/model",
    repeticion: int = 1,
) -> ResultRow:
    return ResultRow(
        id=case_id,
        modelo=modelo,
        tipo_modelo="small",
        repeticion=repeticion,
        respuesta="respuesta",
        correccion=human,
        correccion_juez=judge,
    )


def test_the_matrix_follows_the_order_of_the_grade_labels() -> None:
    assert GRADE_ORDER == (C, P, I)


def test_no_rows_give_an_empty_report_without_dividing_by_zero() -> None:
    assert agreement([]) == AgreementReport(
        n=0,
        raw_agreement=None,
        kappa=None,
        confusion=((0, 0, 0), (0, 0, 0), (0, 0, 0)),
        disagreements=(),
    )


def test_only_rows_graded_by_both_are_compared() -> None:
    rows = [row(1, C, C), row(2, C, None), row(3, None, I), row(4, None, None)]

    report = agreement(rows)

    assert report.n == 1
    assert report.raw_agreement == 1.0


def test_perfect_agreement_over_several_labels_has_kappa_one() -> None:
    rows = [row(1, C, C), row(2, P, P), row(3, I, I), row(4, C, C)]

    report = agreement(rows)

    assert report.raw_agreement == 1.0
    assert report.kappa == pytest.approx(1.0)
    assert report.confusion == ((2, 0, 0), (0, 1, 0), (0, 0, 1))
    assert report.disagreements == ()


def test_kappa_is_undefined_when_both_graders_used_one_single_label() -> None:
    report = agreement([row(1, C, C), row(2, C, C), row(3, C, C)])

    assert report.n == 3
    assert report.raw_agreement == 1.0
    assert report.kappa is None


def test_kappa_is_zero_when_only_one_grader_used_a_single_label() -> None:
    report = agreement([row(1, C, C), row(2, C, I), row(3, C, C), row(4, C, P)])

    assert report.raw_agreement == 0.5
    assert report.kappa == pytest.approx(0.0)


def test_kappa_matches_a_hand_computed_example() -> None:
    # Human on rows, judge on columns:      C  P  I
    #                                   C   4  1  0     observed agreement = 7/10
    #                                   P   1  1  1     expected agreement = (5*5 + 3*2 + 2*3)/100
    #                                   I   0  0  2     kappa = (0.70 - 0.37) / (1 - 0.37)
    pairs = [(C, C)] * 4 + [(C, P), (P, C), (P, P), (P, I)] + [(I, I)] * 2
    rows = [row(index, human, judge) for index, (human, judge) in enumerate(pairs, start=1)]

    report = agreement(rows)

    assert report.n == 10
    assert report.raw_agreement == pytest.approx(0.7)
    assert report.confusion == ((4, 1, 0), (1, 1, 1), (0, 0, 2))
    assert report.kappa == pytest.approx(0.33 / 0.63)


def test_kappa_is_negative_when_the_graders_systematically_disagree() -> None:
    report = agreement([row(1, C, I), row(2, I, C)])

    assert report.raw_agreement == 0.0
    assert report.kappa == pytest.approx(-1.0)


def test_disagreements_name_the_case_the_model_and_both_grades() -> None:
    rows = [
        row(1, C, C, modelo="a/one"),
        row(1, P, I, modelo="b/two"),
        row(2, I, C, modelo="a/one", repeticion=2),
    ]

    report = agreement(rows)

    assert report.disagreements == (
        Disagreement(case_id=1, model="b/two", repetition=1, human=P, judge=I),
        Disagreement(case_id=2, model="a/one", repetition=2, human=I, judge=C),
    )


def test_cohen_kappa_of_an_empty_matrix_is_undefined() -> None:
    assert cohen_kappa(((0, 0, 0), (0, 0, 0), (0, 0, 0))) is None
