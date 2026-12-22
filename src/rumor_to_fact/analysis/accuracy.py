"""Per-model accuracy, computed from the human grades or from the judge grades."""

from dataclasses import dataclass
from typing import Literal

from rumor_to_fact.domain import Case, Grade, ResultRow, is_error_answer, is_model_answer

PARTIAL_CREDIT = 0.5

type GradeSource = Literal["human", "judge"]


@dataclass(frozen=True)
class ModelAccuracy:
    """Grade counts and scores of one model.

    Attributes:
        model: The model as written in the ``modelo`` column.
        kind: The model kind as written in the ``tipo_modelo`` column.
        expected: Answers the current cases ask for: one per case and repetition.
        graded: Expected answers that are there and have a grade. Failed calls and dry-run
            placeholders are not answers.
        correct: Answers graded ``correcta``.
        partial: Answers graded ``parcialmente correcta``.
        incorrect: Answers graded ``incorrecta``.
        errors: Failed calls (rows that hold the error marker).
        strict_accuracy: Share of graded answers that are ``correcta``; None without
            grades.
        lenient_score: Like the strict accuracy, with partial credit for
            ``parcialmente correcta``; None without grades.
    """

    model: str
    kind: str
    expected: int
    graded: int
    correct: int
    partial: int
    incorrect: int
    errors: int
    strict_accuracy: float | None
    lenient_score: float | None

    @property
    def complete(self) -> bool:
        """Whether every expected answer has a grade.

        The scores of two complete models cover the same cases; those of a model with a
        failed, missing or ungraded answer do not.
        """
        return 0 < self.expected == self.graded


def effective_grade(row: ResultRow, source: GradeSource) -> Grade | None:
    """Return the grade that counts for a row, or None when there is none.

    A failed call or a placeholder has no grade whatever its grade columns hold: the
    model gave no answer, so there is nothing a grade could describe. A provider error
    says nothing about how the model handles the language.
    """
    if not is_model_answer(row.respuesta):
        return None
    return row.correccion if source == "human" else row.correccion_juez


def accuracy_by_model(
    rows: list[ResultRow],
    cases: list[Case],
    *,
    repetitions: int = 1,
    source: GradeSource = "human",
    partial_credit: float = PARTIAL_CREDIT,
) -> list[ModelAccuracy]:
    """Score every model, in order of first appearance in ``rows``.

    Rows left behind by a removed case or by a higher number of repetitions are not scored.

    Args:
        rows: The rows of ``resultados.csv``.
        cases: The rows of ``casos.csv``: every model is expected to answer all of them.
        repetitions: How many times each case is sent to each model.
        source: Whose grades to score: the human grader's or the judge model's.
        partial_credit: Points given to ``parcialmente correcta`` in the lenient score.

    Raises:
        ValueError: If ``partial_credit`` is not between 0 and 1.
    """
    if not 0.0 <= partial_credit <= 1.0:
        raise ValueError(f"partial_credit must be between 0 and 1, got {partial_credit}")
    expected = {(case.id, number) for case in cases for number in range(1, repetitions + 1)}
    by_model: dict[str, list[ResultRow]] = {}
    for row in rows:
        by_model.setdefault(row.modelo, []).append(row)
    return [
        _score(model, group, expected, source, partial_credit) for model, group in by_model.items()
    ]


def _score(
    model: str,
    rows: list[ResultRow],
    expected: set[tuple[int, int]],
    source: GradeSource,
    partial_credit: float,
) -> ModelAccuracy:
    scored = [row for row in rows if (row.id, row.repeticion) in expected]
    grades = [grade for row in scored if (grade := effective_grade(row, source)) is not None]
    graded = len(grades)
    correct = grades.count(Grade.CORRECT)
    partial = grades.count(Grade.PARTIAL)
    return ModelAccuracy(
        model=model,
        kind=rows[0].tipo_modelo,
        expected=len(expected),
        graded=graded,
        correct=correct,
        partial=partial,
        incorrect=grades.count(Grade.INCORRECT),
        errors=sum(is_error_answer(row.respuesta) for row in scored),
        strict_accuracy=correct / graded if graded else None,
        lenient_score=(correct + partial_credit * partial) / graded if graded else None,
    )
