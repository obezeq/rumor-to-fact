"""A/B test of judge prompt versions against the author grades."""

from collections.abc import Callable
from dataclasses import dataclass

from rumor_to_fact.analysis.agreement import agreement
from rumor_to_fact.domain import Grade, ResultRow, RowKey

MIN_COMMON_ROWS = 10


@dataclass(frozen=True)
class VariantScore:
    """How well one judge prompt version matches the author grades.

    Attributes:
        name: The variant name, for example ``v1``.
        n: Rows graded by the author and by every variant: the same rows for all.
        raw_agreement: Share of those rows with the same grade; None when ``n`` is 0.
        kappa: Cohen's kappa against the author grades; None when it is undefined.
        coverage: Share of the rows the author graded for which this variant produced a
            grade; None when the author graded none.
    """

    name: str
    n: int
    raw_agreement: float | None
    kappa: float | None
    coverage: float | None = None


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
    """Score every judge variant against the author grades of the main results.

    Rows are matched by case, model and repetition. The author grade is always taken from
    ``human_rows`` and the judge grade from the variant; a variant row about a different
    answer text is left out.

    Every variant is scored on the same rows: those the author graded and every variant
    graded. A variant that fails to produce a grade for a row therefore cannot improve
    its score by dropping that row; the failure shows in its ``coverage`` instead.

    Args:
        human_rows: The main results, holding the author grades.
        variant_rows: The results judged with each prompt version, by variant name.
    """
    gradable = [row for row in human_rows if row.correccion is not None]
    grades = {name: _judge_grades(human_rows, rows) for name, rows in variant_rows.items()}
    common = [row for row in gradable if all(row.key in graded for graded in grades.values())]
    scores: list[VariantScore] = []
    for name, graded in grades.items():
        report = agreement(
            [row.model_copy(update={"correccion_juez": graded[row.key]}) for row in common]
        )
        covered = sum(row.key in graded for row in gradable)
        scores.append(
            VariantScore(
                name=name,
                n=report.n,
                raw_agreement=report.raw_agreement,
                kappa=report.kappa,
                coverage=covered / len(gradable) if gradable else None,
            )
        )
    return scores


def pick_winner(scores: list[VariantScore]) -> VariantScore | None:
    """Return the variant that matches the author grades best, or None when there is none.

    Variants are ranked by kappa, then by raw agreement. When the kappa of a variant is
    undefined, raw agreement alone ranks them all. See ``no_winner_reason`` for the cases
    without a winner.
    """
    if no_winner_reason(scores) is not None:
        return None
    return max(scores, key=_ranking(scores))


def no_winner_reason(scores: list[VariantScore]) -> str | None:
    """Say why no variant can be called the winner, or None when one can.

    There is no winner without compared rows, on fewer than ``MIN_COMMON_ROWS`` of them
    (the statistics would be noise), when the variants did not grade the same answers (a
    variant must not be rewarded for failing to produce grades), or on a tie.
    """
    compared = [score for score in scores if score.raw_agreement is not None]
    if not compared:
        return "no answer was graded by the author and by every variant"
    if compared[0].n < MIN_COMMON_ROWS:
        return (
            f"only {compared[0].n} answers were graded by the author and by every variant, "
            f"and at least {MIN_COMMON_ROWS} are needed"
        )
    if len({score.coverage for score in scores}) > 1:
        return "the variants did not grade the same answers (see Coverage)"
    rank = _ranking(compared)
    best, *others = sorted(compared, key=rank, reverse=True)
    if others and rank(best) == rank(others[0]):
        return "the best variants tie"
    return None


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
        grades = {name: grades.get(row.key) for name, grades in grades_by_variant.items()}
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


def _judge_grades(
    human_rows: list[ResultRow], variant_rows: list[ResultRow]
) -> dict[RowKey, Grade]:
    answers = {row.key: row.respuesta for row in human_rows}
    return {
        row.key: row.correccion_juez
        for row in variant_rows
        if row.correccion_juez is not None and answers.get(row.key) == row.respuesta
    }


def _ranking(scores: list[VariantScore]) -> Callable[[VariantScore], tuple[float, float]]:
    """Return the sort key for these scores: kappa first, unless a kappa is undefined."""
    with_kappa = all(score.kappa is not None for score in scores)

    def rank(score: VariantScore) -> tuple[float, float]:
        agreement_share = score.raw_agreement or 0.0
        return (score.kappa or 0.0, agreement_share) if with_kappa else (agreement_share, 0.0)

    return rank
