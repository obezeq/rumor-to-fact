"""A/B test of judge prompt versions against the human grades."""

from dataclasses import dataclass

from rumor_to_fact.analysis.agreement import agreement
from rumor_to_fact.domain import Grade, ResultRow

type _RowKey = tuple[int, str, int]


@dataclass(frozen=True)
class VariantScore:
    """How well one judge prompt version matches the human grades.

    Attributes:
        name: The variant name, for example ``v1``.
        n: Rows graded by both the human grader and this variant.
        raw_agreement: Share of those rows with the same grade; None when ``n`` is 0.
        kappa: Cohen's kappa against the human grades; None when it is undefined.
    """

    name: str
    n: int
    raw_agreement: float | None
    kappa: float | None


@dataclass(frozen=True)
class VariantDifference:
    """A row that the judge variants graded differently from one another."""

    case_id: int
    model: str
    repetition: int
    human: Grade | None
    grades: dict[str, Grade | None]


def compare_judge_variants(
    human_rows: list[ResultRow], variant_rows: dict[str, list[ResultRow]]
) -> list[VariantScore]:
    """Score every judge variant against the human grades of the main results.

    Rows are matched by case, model and repetition. The human grade is always taken from
    ``human_rows`` and the judge grade from the variant; a variant row about a different
    answer text is left out.

    Args:
        human_rows: The main results, holding the human grades.
        variant_rows: The results judged with each prompt version, by variant name.
    """
    scores: list[VariantScore] = []
    for name, rows in variant_rows.items():
        grades = _judge_grades(human_rows, rows)
        report = agreement(
            [
                row.model_copy(update={"correccion_juez": grades.get(_key(row))})
                for row in human_rows
            ]
        )
        scores.append(
            VariantScore(
                name=name, n=report.n, raw_agreement=report.raw_agreement, kappa=report.kappa
            )
        )
    return scores


def pick_winner(scores: list[VariantScore]) -> VariantScore | None:
    """Return the variant that matches the human grades best, or None when there is none.

    Variants are ranked by kappa, then by raw agreement. An undefined kappa ranks as 1:
    with compared rows it only happens when both graders gave one single label to every
    row, which is perfect agreement. There is no winner without compared rows or when
    the best two variants tie.
    """
    ranked = sorted(
        (score for score in scores if score.raw_agreement is not None),
        key=_rank,
        reverse=True,
    )
    if not ranked:
        return None
    if len(ranked) > 1 and _rank(ranked[0]) == _rank(ranked[1]):
        return None
    return ranked[0]


def variant_differences(
    human_rows: list[ResultRow], variant_rows: dict[str, list[ResultRow]]
) -> list[VariantDifference]:
    """List the rows where at least two variants gave different grades.

    A row that a variant left ungraded does not count as a difference by itself.
    """
    grades_by_variant = {
        name: _judge_grades(human_rows, rows) for name, rows in variant_rows.items()
    }
    differences: list[VariantDifference] = []
    for row in human_rows:
        grades = {name: grades.get(_key(row)) for name, grades in grades_by_variant.items()}
        if len({grade for grade in grades.values() if grade is not None}) > 1:
            differences.append(
                VariantDifference(
                    case_id=row.id,
                    model=row.modelo,
                    repetition=row.repeticion,
                    human=row.correccion,
                    grades=grades,
                )
            )
    return differences


def _key(row: ResultRow) -> _RowKey:
    return (row.id, row.modelo, row.repeticion)


def _judge_grades(
    human_rows: list[ResultRow], variant_rows: list[ResultRow]
) -> dict[_RowKey, Grade]:
    answers = {_key(row): row.respuesta for row in human_rows}
    return {
        _key(row): row.correccion_juez
        for row in variant_rows
        if row.correccion_juez is not None and answers.get(_key(row)) == row.respuesta
    }


def _rank(score: VariantScore) -> tuple[float, float]:
    kappa = 1.0 if score.kappa is None else score.kappa
    return (kappa, score.raw_agreement or 0.0)
