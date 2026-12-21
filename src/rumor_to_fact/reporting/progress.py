"""The project's progress checklist, shown in the README and by ``rtf status``."""

from dataclasses import dataclass

from rumor_to_fact.analysis.accuracy import GradeSource, effective_grade, is_error_response
from rumor_to_fact.domain import Case, ResultRow
from rumor_to_fact.settings import EvaluationConfig
from rumor_to_fact.validation import MAX_CASES, MIN_CASES


@dataclass(frozen=True)
class ProgressItem:
    """One step of the project, with its real counts and whether it is finished."""

    label: str
    detail: str
    done: bool


def progress(
    cases: list[Case], rows: list[ResultRow], config: EvaluationConfig
) -> list[ProgressItem]:
    """Measure how far the evaluation is: cases, responses, human grades, judge grades."""
    return [
        ProgressItem(
            label="Cases written",
            detail=f"{len(cases)} of {MIN_CASES} to {MAX_CASES}",
            done=MIN_CASES <= len(cases) <= MAX_CASES,
        ),
        _responses(cases, rows, config),
        _grades("Human grades", rows, "human"),
        _grades("Judge grades", rows, "judge"),
    ]


def render_checklist(items: list[ProgressItem]) -> str:
    """Render the items as a markdown task list, one line per item."""
    return "\n".join(
        f"- [{'x' if item.done else ' '}] {item.label}: {item.detail}" for item in items
    )


def _responses(cases: list[Case], rows: list[ResultRow], config: EvaluationConfig) -> ProgressItem:
    expected = len(cases) * len(config.models) * config.params.repetitions
    failed = sum(is_error_response(row.respuesta) for row in rows)
    collected = len(rows) - failed
    detail = f"{collected} of {expected}"
    if failed:
        detail += f" ({failed} failed {'call' if failed == 1 else 'calls'})"
    return ProgressItem(label="Responses collected", detail=detail, done=0 < expected <= collected)


def _grades(label: str, rows: list[ResultRow], source: GradeSource) -> ProgressItem:
    graded = sum(effective_grade(row, source) is not None for row in rows)
    return ProgressItem(
        label=label, detail=f"{graded} of {len(rows)}", done=0 < len(rows) == graded
    )
