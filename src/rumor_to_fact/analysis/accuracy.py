"""Per-model accuracy, computed from the human grades or from the judge grades."""

from dataclasses import dataclass
from typing import Literal

from rumor_to_fact.domain import Grade, ResultRow

ERROR_PREFIX = "[ERROR"
PARTIAL_CREDIT = 0.5

type GradeSource = Literal["human", "judge"]


@dataclass(frozen=True)
class ModelAccuracy:
    """Grade counts and scores of one model.

    Attributes:
        model: The model as written in the ``modelo`` column.
        kind: The model kind as written in the ``tipo_modelo`` column.
        answers: Every row of the model, graded or not.
        graded: Rows that have a grade, plus the failed calls.
        correct: Rows graded ``correcta``.
        partial: Rows graded ``parcialmente correcta``.
        incorrect: Rows graded ``incorrecta``, including the failed calls.
        errors: Failed calls (answers that start with the error marker).
        strict_accuracy: Share of graded rows that are ``correcta``; None without grades.
        lenient_score: Like the strict accuracy, with partial credit for
            ``parcialmente correcta``; None without grades.
    """

    model: str
    kind: str
    answers: int
    graded: int
    correct: int
    partial: int
    incorrect: int
    errors: int
    strict_accuracy: float | None
    lenient_score: float | None


def is_error_response(answer: str) -> bool:
    """Tell whether an answer is the marker the runner writes for a failed call."""
    return answer.lstrip().startswith(ERROR_PREFIX)


def effective_grade(row: ResultRow, source: GradeSource) -> Grade | None:
    """Return the grade that counts for a row, or None when it is still ungraded.

    A failed call is incorrect whatever its grade columns hold: the model gave no answer.
    """
    if is_error_response(row.respuesta):
        return Grade.INCORRECT
    return row.correccion if source == "human" else row.correccion_juez


def accuracy_by_model(
    rows: list[ResultRow],
    *,
    source: GradeSource = "human",
    partial_credit: float = PARTIAL_CREDIT,
) -> list[ModelAccuracy]:
    """Score every model, in order of first appearance in ``rows``.

    Args:
        rows: The rows of ``resultados.csv``.
        source: Whose grades to score: the human grader's or the judge model's.
        partial_credit: Points given to ``parcialmente correcta`` in the lenient score.

    Raises:
        ValueError: If ``partial_credit`` is not between 0 and 1.
    """
    if not 0.0 <= partial_credit <= 1.0:
        raise ValueError(f"partial_credit must be between 0 and 1, got {partial_credit}")
    by_model: dict[str, list[ResultRow]] = {}
    for row in rows:
        by_model.setdefault(row.modelo, []).append(row)
    return [_score(model, group, source, partial_credit) for model, group in by_model.items()]


def _score(
    model: str, rows: list[ResultRow], source: GradeSource, partial_credit: float
) -> ModelAccuracy:
    grades = [grade for row in rows if (grade := effective_grade(row, source)) is not None]
    graded = len(grades)
    correct = grades.count(Grade.CORRECT)
    partial = grades.count(Grade.PARTIAL)
    return ModelAccuracy(
        model=model,
        kind=rows[0].tipo_modelo,
        answers=len(rows),
        graded=graded,
        correct=correct,
        partial=partial,
        incorrect=grades.count(Grade.INCORRECT),
        errors=sum(is_error_response(row.respuesta) for row in rows),
        strict_accuracy=correct / graded if graded else None,
        lenient_score=(correct + partial_credit * partial) / graded if graded else None,
    )
