"""Reader for ``casos.csv``, the hand-written test cases."""

from pathlib import Path

from pydantic import ValidationError

from rumor_to_fact.domain import CASE_COLUMNS, Case
from rumor_to_fact.storage.table import TableFileError, describe, read_table


class CasesFileError(TableFileError):
    """The cases file is missing, is not UTF-8 or does not match the required columns."""


def read_cases(path: Path) -> list[Case]:
    """Read the test cases in file order, keeping every text field verbatim.

    Raises:
        CasesFileError: If the file is missing, is not UTF-8, has a header other than
            ``CASE_COLUMNS`` or holds a malformed row. The message names the line.
    """
    cases: list[Case] = []
    for line, cells in read_table(path, CASE_COLUMNS, CasesFileError):
        try:
            cases.append(Case.model_validate(cells))
        except ValidationError as error:
            raise CasesFileError(f"{path}, line {line}: {describe(error)}") from error
    return cases
