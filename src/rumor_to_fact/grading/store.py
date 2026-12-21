"""Saving grades into the results file without stepping on the other grader.

The author and the judge can work on the same file at the same time: a judge run takes
minutes, and the author may be grading in another terminal meanwhile. Each of them
therefore saves only its own pair of columns onto the file as it is at that moment.
"""

from collections.abc import Sequence
from pathlib import Path

from rumor_to_fact.domain import ResultRow
from rumor_to_fact.storage.results import read_results, write_results

HUMAN_COLUMNS = ("correccion", "justificacion")
JUDGE_COLUMNS = ("correccion_juez", "justificacion_juez")


def save_columns(path: Path, rows: list[ResultRow], columns: Sequence[str]) -> None:
    """Write ``columns`` of ``rows`` into the results file, leaving every other cell alone.

    The file is read again first, so cells written by someone else since ``rows`` were
    loaded are kept. Rows are matched by case, model and repetition. A row whose answer
    on disk is no longer the one in ``rows`` is left as it is, because the grade describes
    another text, and a row that is no longer in the file is not added back.

    Raises:
        ResultsFileError: If the file on disk cannot be read as a results file.
    """
    mine = {(row.id, row.modelo, row.repeticion): row for row in rows}
    merged: list[ResultRow] = []
    for stored in read_results(path):
        source = mine.get((stored.id, stored.modelo, stored.repeticion))
        if source is None or source.respuesta != stored.respuesta:
            merged.append(stored)
            continue
        update = {column: getattr(source, column) for column in columns}
        merged.append(stored.model_copy(update=update))
    write_results(path, merged)
