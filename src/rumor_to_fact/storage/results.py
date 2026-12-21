"""Reader, writer and merge for ``resultados.csv``, the answers and their grades."""

import csv
import fcntl
import os
import threading
from collections.abc import Iterator
from contextlib import contextmanager
from pathlib import Path

from pydantic import ValidationError

from rumor_to_fact.domain import RESULT_COLUMNS, Grade, ResultRow, RowKey
from rumor_to_fact.storage.table import TableFileError, describe, read_table

_GRADE_COLUMNS = ("correccion", "correccion_juez")


class ResultsFileError(TableFileError):
    """The results file is not UTF-8, has the wrong columns or holds an invalid row."""


def read_results(path: Path) -> list[ResultRow]:
    """Read the result rows; a file that does not exist yet means no results.

    Grade cells are matched ignoring case and surrounding spaces, because the author may
    type them by hand. Anything that is not one of the three labels is rejected rather
    than guessed.

    Raises:
        ResultsFileError: If the file is not UTF-8, has a header other than
            ``RESULT_COLUMNS``, or holds a malformed row, an unknown grade or two rows
            for the same case, model and repetition. The message names the line.
    """
    if not path.exists():
        return []
    rows: list[ResultRow] = []
    seen: set[RowKey] = set()
    for line, cells in read_table(path, RESULT_COLUMNS, ResultsFileError):
        record: dict[str, object] = dict(cells)
        for column in _GRADE_COLUMNS:
            record[column] = _parse_grade(cells[column], f"{path}, line {line}", column)
        try:
            row = ResultRow.model_validate(record)
        except ValidationError as error:
            raise ResultsFileError(f"{path}, line {line}: {describe(error)}") from error
        if row.key in seen:
            raise ResultsFileError(
                f"{path}, line {line}: second row for case {row.id}, model {row.modelo}, "
                f"repetition {row.repeticion}"
            )
        seen.add(row.key)
        rows.append(row)
    return rows


def write_results(path: Path, rows: list[ResultRow]) -> None:
    """Write the rows ordered by case, model and repetition, as UTF-8 without a BOM.

    The file is written next to the target and then moved over it, so an interrupted
    write never leaves a truncated results file behind. The temporary name is unique to
    the writer, so two writers never share one.
    """
    path.parent.mkdir(parents=True, exist_ok=True)
    temporary = path.with_name(f"{path.name}.{os.getpid()}.{threading.get_ident()}.tmp")
    try:
        with temporary.open("w", encoding="utf-8", newline="") as handle:
            writer = csv.DictWriter(
                handle,
                fieldnames=RESULT_COLUMNS,
                quoting=csv.QUOTE_MINIMAL,
                lineterminator="\n",
            )
            writer.writeheader()
            writer.writerows(
                row.model_dump(mode="json") for row in sorted(rows, key=lambda row: row.key)
            )
        temporary.replace(path)
    finally:
        temporary.unlink(missing_ok=True)


def merge_results(existing: list[ResultRow], fresh: list[ResultRow]) -> list[ResultRow]:
    """Merge freshly produced rows into the rows already on disk.

    Rows are matched by case, model and repetition. A fresh row whose answer equals the
    stored one keeps the stored human and judge grades; a fresh row with a different
    answer starts ungraded, because the old grades describe another text. Stored rows
    that were not produced again are kept untouched.
    """
    merged = {row.key: row.model_copy() for row in existing}
    for row in fresh:
        merged[row.key] = _with_grades_from(merged.get(row.key), row)
    return sorted(merged.values(), key=lambda row: row.key)


@contextmanager
def locked(path: Path) -> Iterator[None]:
    """Hold an exclusive lock on the results file for one read-modify-write.

    The lock is a ``<name>.lock`` file next to the results file. Everything that reads
    the file, changes some rows and writes it back does so inside this lock, so the
    author's grading session, the judge and a run never overwrite one another's cells.
    The lock is not re-entrant: do not nest it.
    """
    path.parent.mkdir(parents=True, exist_ok=True)
    with path.with_name(f"{path.name}.lock").open("w", encoding="utf-8") as handle:
        fcntl.flock(handle, fcntl.LOCK_EX)
        try:
            yield
        finally:
            fcntl.flock(handle, fcntl.LOCK_UN)


def _with_grades_from(stored: ResultRow | None, fresh: ResultRow) -> ResultRow:
    source = stored if stored is not None and stored.respuesta == fresh.respuesta else None
    return fresh.model_copy(
        update={
            "correccion": source.correccion if source else None,
            "justificacion": source.justificacion if source else "",
            "correccion_juez": source.correccion_juez if source else None,
            "justificacion_juez": source.justificacion_juez if source else "",
        }
    )


def _parse_grade(cell: str, where: str, column: str) -> Grade | None:
    label = cell.strip().casefold()
    if not label:
        return None
    try:
        return Grade(label)
    except ValueError:
        allowed = ", ".join(grade.value for grade in Grade)
        raise ResultsFileError(
            f"{where}: column {column} holds {cell!r}; expected one of {allowed}, or empty"
        ) from None
