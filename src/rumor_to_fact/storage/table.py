"""Strict CSV table reading shared by the cases and results adapters."""

import csv
from collections.abc import Sequence
from pathlib import Path

from pydantic import ValidationError


class TableFileError(Exception):
    """A CSV file is missing, unreadable or does not have the expected shape."""


def read_table(
    path: Path, columns: Sequence[str], error: type[TableFileError]
) -> list[tuple[int, dict[str, str]]]:
    """Read a CSV file whose header must be exactly ``columns``.

    Cells are returned verbatim (no stripping). A leading byte order mark is accepted
    because spreadsheet programs add one; blank lines are skipped.

    Args:
        path: The CSV file to read.
        columns: The required header, in order.
        error: The exception type raised for every problem found.

    Returns:
        One ``(line number, cells by column)`` pair per data row. The line number is the
        line where the row ends, which is what an editor shows for a single-line row.
    """
    expected = list(columns)
    rows: list[tuple[int, dict[str, str]]] = []
    try:
        with path.open(encoding="utf-8-sig", newline="") as handle:
            reader = csv.reader(handle)
            header = next(reader, None)
            if header != expected:
                found = "an empty file" if header is None else ",".join(header)
                raise error(
                    f"{path}: the header must be exactly {','.join(expected)} (found {found})"
                )
            for cells in reader:
                if not cells:
                    continue
                if len(cells) != len(expected):
                    raise error(
                        f"{path}, line {reader.line_num}: expected {len(expected)} fields, "
                        f"found {len(cells)}"
                    )
                rows.append((reader.line_num, dict(zip(expected, cells, strict=True))))
    except FileNotFoundError as cause:
        raise error(f"{path}: file not found") from cause
    except UnicodeDecodeError as cause:
        raise error(f"{path}: the file is not valid UTF-8 ({cause.reason})") from cause
    except csv.Error as cause:
        raise error(f"{path}: malformed CSV ({cause})") from cause
    return rows


def describe(error: ValidationError) -> str:
    """Summarise a validation error as ``column: problem`` pairs on one line."""
    return "; ".join(
        f"{'.'.join(str(part) for part in issue['loc'])}: {issue['msg']}"
        for issue in error.errors()
    )
