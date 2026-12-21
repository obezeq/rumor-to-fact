"""Saving grades into the results file without stepping on the other grader.

The author and the judge can work on the same file at the same time: a judge run takes
minutes, and the author may be grading in another terminal meanwhile. Each of them
therefore saves only its own pair of columns onto the file as it is at that moment, and
does so inside the lock of the results file, so that neither can overwrite a save of the
other that happens in between.
"""

from collections.abc import Sequence
from pathlib import Path

from rumor_to_fact.domain import ResultRow
from rumor_to_fact.storage.results import locked, read_results, write_results

HUMAN_COLUMNS = ("correccion", "justificacion")
JUDGE_COLUMNS = ("correccion_juez", "justificacion_juez")
SAVE_EVERY = 10


def save_columns(path: Path, rows: list[ResultRow], columns: Sequence[str]) -> None:
    """Write ``columns`` of ``rows`` into the results file, leaving every other cell alone.

    The file is read again first, inside its lock, so cells written by someone else since
    ``rows`` were loaded are kept. Rows are matched by case, model and repetition. A row
    whose answer on disk is no longer the one in ``rows`` is left as it is, because the
    grade describes another text, and a row that is no longer in the file is not added
    back.

    Raises:
        ResultsFileError: If the file on disk cannot be read as a results file.
    """
    mine = {row.key: row for row in rows}
    with locked(path):
        merged: list[ResultRow] = []
        for stored in read_results(path):
            source = mine.get(stored.key)
            if source is None or source.respuesta != stored.respuesta:
                merged.append(stored)
                continue
            update = {column: getattr(source, column) for column in columns}
            merged.append(stored.model_copy(update=update))
        write_results(path, merged)


class ColumnSaver:
    """Saves one grader's columns a few rows at a time, so a long run can be interrupted."""

    def __init__(self, path: Path, columns: Sequence[str], *, every: int = SAVE_EVERY) -> None:
        """Save ``columns`` into ``path`` once ``every`` rows have been added."""
        self._path = path
        self._columns = columns
        self._every = every
        self._pending: list[ResultRow] = []

    def add(self, row: ResultRow) -> None:
        """Take a graded row; save when enough of them have gathered."""
        self._pending.append(row)
        if len(self._pending) >= self._every:
            self.flush()

    def flush(self) -> None:
        """Save the rows not saved yet."""
        if self._pending:
            save_columns(self._path, self._pending, self._columns)
            self._pending = []
