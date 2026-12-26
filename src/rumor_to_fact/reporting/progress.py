"""The project's progress checklist, shown in the README and by ``rtf status``."""

from dataclasses import dataclass

from rumor_to_fact.analysis.accuracy import GradeSource, effective_grade
from rumor_to_fact.domain import (
    Case,
    ResultRow,
    RowKey,
    is_error_answer,
    is_model_answer,
    is_placeholder_answer,
)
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
    """Measure how far the evaluation is: cases, responses, author grades, judge grades."""
    return [
        ProgressItem(
            label="Cases written",
            detail=f"{len(cases)} (the assignment asks for {MIN_CASES} to {MAX_CASES})",
            done=MIN_CASES <= len(cases) <= MAX_CASES,
        ),
        _responses(cases, rows, config),
        _grades("Author grades", rows, "human"),
        _grades("Judge grades", rows, "judge"),
    ]


def render_checklist(items: list[ProgressItem]) -> str:
    """Render the items as a markdown task list, one line per item."""
    return "\n".join(
        f"- [{'x' if item.done else ' '}] {item.label}: {item.detail}" for item in items
    )


def _responses(cases: list[Case], rows: list[ResultRow], config: EvaluationConfig) -> ProgressItem:
    """Count the answers of the calls the current cases and config ask for.

    A row counts only when its case, its model and its repetition are among them, so rows
    left behind by a model or a case that was removed cannot make the step look finished.
    """
    wanted = _wanted_keys(cases, config)
    model_ids = _model_ids(config)
    ours = [row for row in rows if (row.id, model_ids.get(row.modelo), row.repeticion) in wanted]
    collected = sum(is_model_answer(row.respuesta) for row in ours)
    notes = [
        _counted(sum(is_error_answer(row.respuesta) for row in ours), "failed call"),
        _counted(sum(is_placeholder_answer(row.respuesta) for row in ours), "dry-run placeholder"),
        _counted(len(rows) - len(ours), "row", " not in the current config"),
    ]
    detail = f"{collected} of {len(wanted)}" if wanted else "0 (no cases written yet)"
    if any(notes):
        detail += f" ({', '.join(note for note in notes if note)})"
    return ProgressItem(
        label="Responses collected", detail=detail, done=0 < len(wanted) <= collected
    )


def _grades(label: str, rows: list[ResultRow], source: GradeSource) -> ProgressItem:
    """Count the graded answers; failed calls and placeholders have nothing to grade."""
    answers = [row for row in rows if is_model_answer(row.respuesta)]
    graded = sum(effective_grade(row, source) is not None for row in answers)
    detail = f"{graded} of {len(answers)}" if answers else "0 (no answers to grade yet)"
    return ProgressItem(label=label, detail=detail, done=0 < len(answers) == graded)


def _wanted_keys(cases: list[Case], config: EvaluationConfig) -> set[RowKey]:
    return {
        (case.id, model.id, repetition)
        for case in cases
        for model in config.models
        for repetition in range(1, config.params.repetitions + 1)
    }


def _model_ids(config: EvaluationConfig) -> dict[str, str]:
    """Map what the ``modelo`` column may hold (model id or label) to the model id."""
    names: dict[str, str] = {}
    for model in config.models:
        names[model.id] = model.id
        names[model.label] = model.id
    return names


def _counted(count: int, noun: str, suffix: str = "") -> str:
    """Return ``"3 nouns suffix"``, or nothing when there are none."""
    if not count:
        return ""
    return f"{count} {noun}{'' if count == 1 else 's'}{suffix}"
