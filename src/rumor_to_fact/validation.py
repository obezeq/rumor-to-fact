"""Checks on the hand-written test cases against what the assignment asks for."""

from collections import Counter
from dataclasses import dataclass
from enum import StrEnum

from rumor_to_fact.domain import Case

MIN_CASES = 15
MAX_CASES = 20
MIN_CRITERION_LENGTH = 40

_TEXT_FIELDS = ("entrada", "respuesta_esperada", "criterio", "fenomeno")


class Severity(StrEnum):
    """How serious an issue is: errors break the assignment's rules, warnings are advice."""

    ERROR = "error"
    WARNING = "warning"


@dataclass(frozen=True)
class Issue:
    """One problem found in the test cases."""

    severity: Severity
    message: str


def validate_cases(cases: list[Case]) -> list[Issue]:
    """Check the cases and return every issue found, dataset-wide issues first.

    Errors: a number of cases outside 15 to 20, a repeated id, an empty field, and a
    ``fenomeno`` that is not the same in every row. Warnings: ids that do not run from 1
    in order, and a criterion so short that it is probably too vague.

    An empty dataset has nothing to check, so it has no issues.
    """
    if not cases:
        return []
    return [
        *_count_issues(cases),
        *_id_issues(cases),
        *_phenomenon_issues(cases),
        *(issue for case in cases for issue in _case_issues(case)),
    ]


def _count_issues(cases: list[Case]) -> list[Issue]:
    if MIN_CASES <= len(cases) <= MAX_CASES:
        return []
    return [_error(f"the assignment asks for {MIN_CASES} to {MAX_CASES} cases; found {len(cases)}")]


def _id_issues(cases: list[Case]) -> list[Issue]:
    ids = [case.id for case in cases]
    repeated = sorted(case_id for case_id, count in Counter(ids).items() if count > 1)
    if repeated:
        return [_error(f"id {case_id} is used by more than one case") for case_id in repeated]
    if ids != list(range(1, len(ids) + 1)):
        return [_warning(f"ids should run from 1 to {len(ids)} in order, without gaps")]
    return []


def _phenomenon_issues(cases: list[Case]) -> list[Issue]:
    values = list(dict.fromkeys(case.fenomeno for case in cases if case.fenomeno.strip()))
    if len(values) <= 1:
        return []
    listed = ", ".join(repr(value) for value in values)
    return [_error(f"fenomeno must be the same in every row; found {len(values)} values: {listed}")]


def _case_issues(case: Case) -> list[Issue]:
    issues = [
        _error(f"case {case.id}: {field} is empty")
        for field in _TEXT_FIELDS
        if not getattr(case, field).strip()
    ]
    length = len(case.criterio.strip())
    if 0 < length < MIN_CRITERION_LENGTH:
        issues.append(
            _warning(
                f"case {case.id}: criterio is {length} characters long "
                f"(under {MIN_CRITERION_LENGTH}) and may be too vague to grade with"
            )
        )
    return issues


def _error(message: str) -> Issue:
    return Issue(Severity.ERROR, message)


def _warning(message: str) -> Issue:
    return Issue(Severity.WARNING, message)
