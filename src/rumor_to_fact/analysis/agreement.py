"""Agreement between the human grades and the judge grades."""

from dataclasses import dataclass

from rumor_to_fact.domain import Grade, ResultRow

GRADE_ORDER: tuple[Grade, ...] = tuple(Grade)

type ConfusionMatrix = tuple[tuple[int, ...], ...]


@dataclass(frozen=True)
class Disagreement:
    """A row that the human grader and the judge graded differently."""

    case_id: int
    model: str
    repetition: int
    human: Grade
    judge: Grade


@dataclass(frozen=True)
class AgreementReport:
    """How far the judge grades match the human grades.

    Attributes:
        n: Rows graded by both.
        raw_agreement: Share of those rows with the same grade; None when ``n`` is 0.
        kappa: Cohen's kappa; None when it is undefined (see ``cohen_kappa``).
        confusion: Counts with the human grade on rows and the judge grade on columns,
            both in ``GRADE_ORDER``.
        disagreements: The rows graded differently, in file order.
    """

    n: int
    raw_agreement: float | None
    kappa: float | None
    confusion: ConfusionMatrix
    disagreements: tuple[Disagreement, ...]


def agreement(rows: list[ResultRow]) -> AgreementReport:
    """Compare the two grades on every row that has both.

    Failed calls are compared like any other row: they only count when both the human
    grader and the judge actually graded them.
    """
    counts = [[0] * len(GRADE_ORDER) for _ in GRADE_ORDER]
    disagreements: list[Disagreement] = []
    for row in rows:
        if row.correccion is None or row.correccion_juez is None:
            continue
        counts[GRADE_ORDER.index(row.correccion)][GRADE_ORDER.index(row.correccion_juez)] += 1
        if row.correccion != row.correccion_juez:
            disagreements.append(
                Disagreement(
                    case_id=row.id,
                    model=row.modelo,
                    repetition=row.repeticion,
                    human=row.correccion,
                    judge=row.correccion_juez,
                )
            )
    confusion = tuple(tuple(line) for line in counts)
    n = sum(sum(line) for line in confusion)
    return AgreementReport(
        n=n,
        raw_agreement=(n - len(disagreements)) / n if n else None,
        kappa=cohen_kappa(confusion),
        confusion=confusion,
        disagreements=tuple(disagreements),
    )


def cohen_kappa(confusion: ConfusionMatrix) -> float | None:
    """Compute Cohen's kappa from a square confusion matrix.

    Kappa is ``(observed - expected) / (1 - expected)``, where ``expected`` is the
    agreement two graders with these label frequencies would reach by chance.

    Returns:
        The kappa, or None in the two cases where it is undefined: an empty matrix, and
        a matrix where both graders gave one single label to every row (the chance
        agreement is then 1 and the formula divides by zero).
    """
    n = sum(sum(line) for line in confusion)
    if n == 0:
        return None
    size = len(confusion)
    observed = sum(confusion[index][index] for index in range(size)) / n
    row_totals = [sum(line) for line in confusion]
    column_totals = [sum(line[index] for line in confusion) for index in range(size)]
    chance_pairs = sum(
        row_total * column_total
        for row_total, column_total in zip(row_totals, column_totals, strict=True)
    )
    if chance_pairs == n * n:
        return None
    expected = chance_pairs / (n * n)
    return (observed - expected) / (1.0 - expected)
