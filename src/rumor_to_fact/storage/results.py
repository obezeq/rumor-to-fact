"""Reader, writer and merge for ``resultados.csv``, the answers and their grades."""

import csv
from pathlib import Path

from pydantic import ValidationError

from rumor_to_fact.domain import RESULT_COLUMNS, Grade, ResultRow
from rumor_to_fact.storage.table import TableFileError, describe, read_table

_GRADE_COLUMNS = ("correccion", "correccion_juez")

type _RowKey = tuple[int, str, int]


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
    seen: set[_RowKey] = set()
    for line, cells in read_table(path, RESULT_COLUMNS, ResultsFileError):
        record: dict[str, object] = dict(cells)
        for column in _GRADE_COLUMNS:
            record[column] = _parse_grade(cells[column], f"{path}, line {line}", column)
        try:
            row = ResultRow.model_validate(record)
        except ValidationError as error:
            raise ResultsFileError(f"{path}, line {line}: {describe(error)}") from error
        if _key(row) in seen:
            raise ResultsFileError(
                f"{path}, line {line}: second row for case {row.id}, model {row.modelo}, "
                f"repetition {row.repeticion}"
            )
        seen.add(_key(row))
        rows.append(row)
    return rows


def write_results(path: Path, rows: list[ResultRow]) -> None:
    """Write the rows ordered by case, model and repetition, as UTF-8 without a BOM.

    The file is written next to the target and then moved over it, so an interrupted
    write never leaves a truncated results file behind.
    """
    path.parent.mkdir(parents=True, exist_ok=True)
    temporary = path.with_name(f"{path.name}.tmp")
    try:
        with temporary.open("w", encoding="utf-8", newline="") as handle:
            writer = csv.DictWriter(
                handle,
                fieldnames=RESULT_COLUMNS,
                quoting=csv.QUOTE_MINIMAL,
                lineterminator="\n",
            )
            writer.writeheader()
            writer.writerows(row.model_dump(mode="json") for row in sorted(rows, key=_key))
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
    merged = {_key(row): row.model_copy() for row in existing}
    for row in fresh:
        merged[_key(row)] = _with_grades_from(merged.get(_key(row)), row)
    return sorted(merged.values(), key=_key)


def _key(row: ResultRow) -> _RowKey:
    return (row.id, row.modelo, row.repeticion)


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
