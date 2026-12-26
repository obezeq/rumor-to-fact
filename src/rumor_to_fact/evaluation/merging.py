"""Merging a fresh run into the results on disk without losing work already done."""

import shutil
from dataclasses import dataclass
from pathlib import Path

from rumor_to_fact.domain import ResultRow, is_error_answer, is_placeholder_answer
from rumor_to_fact.storage.results import merge_results


@dataclass(frozen=True)
class MergeOutcome:
    """The merged rows plus what the merge did to the stored ones.

    Attributes:
        rows: The rows to write to the results file.
        kept_answers: Failed calls and dry-run placeholders that were dropped because
            something better was already stored.
        kept_graded: Rows with an author grade that kept their stored answer and grades
            although the run returned another answer.
        cleared_grades: Stored rows that were replaced and so lost their author grade.
        cleared_judge_grades: Stored rows that were replaced and so lost their judge grade.
    """

    rows: list[ResultRow]
    kept_answers: int = 0
    kept_graded: int = 0
    cleared_grades: int = 0
    cleared_judge_grades: int = 0

    @property
    def cleared_any_grade(self) -> bool:
        """Whether the merge removed a grade, which calls for a backup of the old file."""
        return bool(self.cleared_grades or self.cleared_judge_grades)

    def then(self, later: "MergeOutcome") -> "MergeOutcome":
        """Return the outcome of this merge followed by ``later``: its rows, both counts."""
        return MergeOutcome(
            rows=later.rows,
            kept_answers=self.kept_answers + later.kept_answers,
            kept_graded=self.kept_graded + later.kept_graded,
            cleared_grades=self.cleared_grades + later.cleared_grades,
            cleared_judge_grades=self.cleared_judge_grades + later.cleared_judge_grades,
        )


def merge_run(
    existing: list[ResultRow], fresh: list[ResultRow], *, replace_graded: bool = False
) -> MergeOutcome:
    """Merge the rows of a run into the stored rows, protecting answers and grades.

    Three rules decide whether a fresh row replaces the stored row of the same case, model
    and repetition:

    - A failed call never replaces anything but another failed call, and a dry-run
      placeholder never replaces anything but another placeholder.
    - A stored row with an author grade is never replaced by a different answer: providers
      are not deterministic, so a re-run would otherwise wipe the author's grading. The
      new answer stays in the raw log. ``replace_graded`` turns this rule off.
    - Anything else follows ``merge_results``: an unchanged answer keeps its grades and a
      changed answer starts ungraded.

    Every grade the merge removes is counted, so the caller can warn and keep a backup.
    """
    stored = {row.key: row for row in existing}
    accepted: list[ResultRow] = []
    kept_answers = kept_graded = 0
    for row in fresh:
        before = stored.get(row.key)
        if before is not None and _is_lesser(row, before):
            kept_answers += 1
        elif before is not None and not replace_graded and _is_graded_otherwise(before, row):
            kept_graded += 1
        else:
            accepted.append(row)
    merged = merge_results(existing, accepted)
    after = {row.key: row for row in merged}
    return MergeOutcome(
        rows=merged,
        kept_answers=kept_answers,
        kept_graded=kept_graded,
        cleared_grades=sum(
            row.correccion is not None and after[key].correccion is None
            for key, row in stored.items()
        ),
        cleared_judge_grades=sum(
            row.correccion_juez is not None and after[key].correccion_juez is None
            for key, row in stored.items()
        ),
    )


def backup_results(results: Path, target: Path) -> None:
    """Copy the results file byte for byte to ``target``, creating its directory."""
    target.parent.mkdir(parents=True, exist_ok=True)
    shutil.copyfile(results, target)


def _is_lesser(fresh: ResultRow, stored: ResultRow) -> bool:
    """Tell whether ``fresh`` is a failure or a placeholder and ``stored`` is not."""
    return (is_error_answer(fresh.respuesta) and not is_error_answer(stored.respuesta)) or (
        is_placeholder_answer(fresh.respuesta) and not is_placeholder_answer(stored.respuesta)
    )


def _is_graded_otherwise(stored: ResultRow, fresh: ResultRow) -> bool:
    """Tell whether the author graded ``stored`` and ``fresh`` holds another answer."""
    return stored.correccion is not None and stored.respuesta != fresh.respuesta
