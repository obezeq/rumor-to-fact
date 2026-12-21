import pytest

from rumor_to_fact.analysis.ab import (
    VariantDifference,
    VariantScore,
    compare_judge_variants,
    no_winner_reason,
    pick_winner,
    variant_differences,
)
from rumor_to_fact.domain import Grade, ResultRow

C, P, I = Grade.CORRECT, Grade.PARTIAL, Grade.INCORRECT  # noqa: E741


def row(
    case_id: int,
    human: Grade | None = None,
    judge: Grade | None = None,
    *,
    modelo: str = "vendor/model",
    respuesta: str = "respuesta",
) -> ResultRow:
    return ResultRow(
        id=case_id,
        modelo=modelo,
        tipo_modelo="small",
        respuesta=respuesta,
        correccion=human,
        correccion_juez=judge,
    )


HUMAN = [row(1, C), row(2, P), row(3, I), row(4, C)]


def judged(*grades: Grade | None) -> list[ResultRow]:
    return [row(index, None, grade) for index, grade in enumerate(grades, start=1)]


def test_no_variants_give_no_scores() -> None:
    assert compare_judge_variants(HUMAN, {}) == []


def test_each_variant_is_scored_against_the_human_grades() -> None:
    scores = compare_judge_variants(HUMAN, {"v1": judged(C, I, I, I), "v2": judged(C, P, I, C)})

    assert [score.name for score in scores] == ["v1", "v2"]
    assert scores[0].n == 4
    assert scores[0].raw_agreement == 0.5
    assert scores[0].kappa == pytest.approx((0.5 - 0.3125) / (1 - 0.3125))
    assert scores[1] == VariantScore(
        name="v2", n=4, raw_agreement=1.0, kappa=pytest.approx(1.0), coverage=1.0
    )


def test_the_human_grade_always_comes_from_the_main_file() -> None:
    variant = [row(1, I, C), row(2, I, P), row(3, C, I), row(4, I, C)]

    (score,) = compare_judge_variants(HUMAN, {"v1": variant})

    assert score.raw_agreement == 1.0


def test_rows_the_variant_did_not_grade_are_not_compared() -> None:
    (score,) = compare_judge_variants(HUMAN, {"v1": judged(C, None)})

    assert score.n == 1


def test_a_variant_row_about_another_answer_is_not_compared() -> None:
    variant = [row(1, None, C, respuesta="otra respuesta"), row(2, None, P)]

    (score,) = compare_judge_variants(HUMAN, {"v1": variant})

    assert score.n == 1


def test_empty_data_gives_scores_without_statistics() -> None:
    assert compare_judge_variants([], {"v1": []}) == [
        VariantScore(name="v1", n=0, raw_agreement=None, kappa=None, coverage=None)
    ]


def test_every_variant_is_scored_on_the_answers_that_all_of_them_graded() -> None:
    scores = compare_judge_variants(HUMAN, {"v1": judged(C, I, I, I), "v2": judged(C, None, I)})

    assert [score.n for score in scores] == [2, 2]
    assert [score.raw_agreement for score in scores] == [1.0, 1.0]
    assert [score.coverage for score in scores] == [1.0, 0.5]


def test_coverage_counts_only_answers_the_author_graded() -> None:
    human = [row(1, C), row(2, None), row(3, I)]

    (score,) = compare_judge_variants(human, {"v1": judged(C, C, None)})

    assert score.coverage == 0.5


def test_a_variant_that_rarely_produces_a_grade_cannot_win() -> None:
    human = [row(index, C if index % 3 else I) for index in range(1, 31)]
    careful = [row(index, None, C if index % 3 else I) for index in range(1, 31)]
    careful[0] = row(1, None, I)
    lazy = [row(1, None, C), row(2, None, C)]
    variants = {"v1_careful": careful, "v2_parses_two_rows": lazy}

    scores = compare_judge_variants(human, variants)

    assert pick_winner(scores) is None
    assert [score.n for score in scores] == [2, 2]
    assert scores[1].coverage == pytest.approx(2 / 30)
    assert no_winner_reason(scores) is not None


def test_the_winner_has_the_highest_kappa() -> None:
    scores = [
        VariantScore(name="v1", n=10, raw_agreement=0.8, kappa=0.55),
        VariantScore(name="v2", n=10, raw_agreement=0.7, kappa=0.61),
    ]

    assert pick_winner(scores) == scores[1]


def test_raw_agreement_breaks_a_kappa_tie() -> None:
    scores = [
        VariantScore(name="v1", n=10, raw_agreement=0.9, kappa=0.5),
        VariantScore(name="v2", n=10, raw_agreement=0.8, kappa=0.5),
    ]

    assert pick_winner(scores) == scores[0]


def test_an_undefined_kappa_makes_raw_agreement_the_only_yardstick() -> None:
    scores = [
        VariantScore(name="v1", n=10, raw_agreement=0.9, kappa=0.2),
        VariantScore(name="v2", n=10, raw_agreement=0.8, kappa=None),
    ]

    assert pick_winner(scores) == scores[0]


def test_there_is_no_winner_on_too_few_common_answers() -> None:
    scores = [
        VariantScore(name="v1", n=9, raw_agreement=1.0, kappa=1.0),
        VariantScore(name="v2", n=9, raw_agreement=0.5, kappa=0.1),
    ]

    assert pick_winner(scores) is None
    assert no_winner_reason(scores) == (
        "only 9 answers were graded by the author and by every variant, and at least 10 are needed"
    )


def test_there_is_no_winner_when_the_variants_graded_different_answers() -> None:
    scores = [
        VariantScore(name="v1", n=10, raw_agreement=0.9, kappa=0.8, coverage=1.0),
        VariantScore(name="v2", n=10, raw_agreement=1.0, kappa=1.0, coverage=0.4),
    ]

    assert pick_winner(scores) is None


def test_a_clear_winner_has_no_reason_against_it() -> None:
    scores = [
        VariantScore(name="v1", n=10, raw_agreement=0.8, kappa=0.55),
        VariantScore(name="v2", n=10, raw_agreement=0.7, kappa=0.61),
    ]

    assert no_winner_reason(scores) is None


def test_there_is_no_winner_on_an_exact_tie() -> None:
    scores = [
        VariantScore(name="v1", n=10, raw_agreement=0.8, kappa=0.5),
        VariantScore(name="v2", n=10, raw_agreement=0.8, kappa=0.5),
    ]

    assert pick_winner(scores) is None
    assert no_winner_reason(scores) == "the best variants tie"


def test_there_is_no_winner_without_compared_rows() -> None:
    assert pick_winner([]) is None
    assert pick_winner([VariantScore(name="v1", n=0, raw_agreement=None, kappa=None)]) is None


def test_a_single_variant_with_data_wins() -> None:
    score = VariantScore(name="v1", n=10, raw_agreement=1.0, kappa=1.0)

    assert pick_winner([score]) == score


def test_differences_list_the_rows_where_the_variants_gave_different_grades() -> None:
    variants = {"v1": judged(C, I, I, I), "v2": judged(C, P, I, C)}

    assert variant_differences(HUMAN, variants) == [
        VariantDifference(
            case_id=2, model="vendor/model", repetition=1, human=P, grades={"v1": I, "v2": P}
        ),
        VariantDifference(
            case_id=4, model="vendor/model", repetition=1, human=C, grades={"v1": I, "v2": C}
        ),
    ]


def test_a_row_graded_by_one_variant_only_is_not_a_difference() -> None:
    variants = {"v1": judged(C, I), "v2": judged(C, None)}

    assert variant_differences(HUMAN, variants) == []


def test_differences_include_rows_without_a_human_grade() -> None:
    human = [row(1)]
    variants = {"v1": judged(C), "v2": judged(I)}

    (difference,) = variant_differences(human, variants)

    assert difference.human is None
    assert difference.grades == {"v1": C, "v2": I}
