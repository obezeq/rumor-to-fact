"""Merging a fresh run into the results on disk without losing work already done."""

import shutil
from dataclasses import dataclass
from pathlib import Path

from rumor_to_fact.domain import ResultRow
from rumor_to_fact.evaluation.runner import is_error_answer
from rumor_to_fact.storage.results import merge_results


@dataclass(frozen=True)
class MergeOutcome:
    """The merged rows plus what the merge did to the stored ones.

    Attributes:
        rows: The rows to write to the results file.
        kept_answers: Failed calls that were dropped because an answer was already stored.
        cleared_grades: Stored rows whose answer changed and so lost their human grade.
    """

    rows: list[ResultRow]
    kept_answers: int
    cleared_grades: int


def merge_run(existing: list[ResultRow], fresh: list[ResultRow]) -> MergeOutcome:
    """Merge the rows of a run into the stored rows, protecting answers and grades.

    A failed call never replaces an answer that is already stored: a rate limit during a
    re-run must not wipe an answer the author has graded. Everything else follows
    ``merge_results``: an unchanged answer keeps its grades and a changed answer starts
    ungraded, which is counted so the caller can warn and keep a backup.
    """
    stored = {_key(row): row for row in existing}
    accepted = [row for row in fresh if not _is_failure_over_answer(stored.get(_key(row)), row)]
    merged = merge_results(existing, accepted)
    cleared = sum(
        1
        for row in merged
        if row.correccion is None
        and _key(row) in stored
        and stored[_key(row)].correccion is not None
    )
    return MergeOutcome(
        rows=merged, kept_answers=len(fresh) - len(accepted), cleared_grades=cleared
    )


def backup_results(results: Path, target: Path) -> None:
    """Copy the results file byte for byte to ``target``, creating its directory."""
    target.parent.mkdir(parents=True, exist_ok=True)
    shutil.copyfile(results, target)


def _key(row: ResultRow) -> tuple[int, str, int]:
    return (row.id, row.modelo, row.repeticion)


def _is_failure_over_answer(stored: ResultRow | None, fresh: ResultRow) -> bool:
    return (
        stored is not None
        and is_error_answer(fresh.respuesta)
        and not is_error_answer(stored.respuesta)
    )
