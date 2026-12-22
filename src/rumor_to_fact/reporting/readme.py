"""The generated README blocks and the marker replacement that keeps them in place."""

import re

from rumor_to_fact.analysis.accuracy import PARTIAL_CREDIT, ModelAccuracy, accuracy_by_model
from rumor_to_fact.analysis.agreement import GRADE_ORDER, AgreementReport, agreement
from rumor_to_fact.domain import Case, ResultRow
from rumor_to_fact.reporting.progress import progress, render_checklist
from rumor_to_fact.reporting.tables import decimal, markdown_table, percent
from rumor_to_fact.settings import EvaluationConfig

BLOCK_NAMES = ("status", "models", "accuracy", "agreement")
NO_RESULTS = "No results yet"

_ANY_MARKER = re.compile(r"<!-- AUTO:[\w-]+:(START|END) -->")


class MarkerError(ValueError):
    """A block's markers are missing, repeated or in the wrong order."""


def render_block(name: str, markdown: str, document: str) -> str:
    """Replace the text between the START and END markers of the block ``name``.

    The markers are ``<!-- AUTO:name:START -->`` and ``<!-- AUTO:name:END -->``. Everything
    outside them is kept byte for byte, and rendering the same block twice changes
    nothing.

    Raises:
        MarkerError: If a marker is missing or repeated, or END comes before START.
    """
    start, end = f"<!-- AUTO:{name}:START -->", f"<!-- AUTO:{name}:END -->"
    for marker in (start, end):
        found = document.count(marker)
        if found != 1:
            raise MarkerError(f"expected the marker {marker} exactly once, found it {found} times")
    head, rest = document.split(start)
    if end not in rest:
        raise MarkerError(f"the marker {end} appears before {start}")
    tail = rest.split(end)[1]
    return f"{head}{start}\n\n{markdown.strip()}\n\n{end}{tail}"


def render_blocks(blocks: dict[str, str], document: str) -> str:
    """Render every block into the document.

    Raises:
        MarkerError: If the markers of any block are missing or malformed.
    """
    for name, markdown in blocks.items():
        document = render_block(name, markdown, document)
    return document


def has_markers(document: str) -> bool:
    """Tell whether the document holds any AUTO marker at all."""
    return _ANY_MARKER.search(document) is not None


def build_readme_blocks(
    cases: list[Case], rows: list[ResultRow], config: EvaluationConfig
) -> dict[str, str]:
    """Build the four generated README blocks from the data, by block name.

    The blocks hold counts, tables and the definitions of the metrics only: the reading
    of the results is the author's and is never generated.
    """
    return {
        "status": render_checklist(progress(cases, rows, config)),
        "models": _models_block(config),
        "accuracy": _accuracy_block(cases, rows, config),
        "agreement": _agreement_block(agreement(rows), _display_names(config)),
    }


def _models_block(config: EvaluationConfig) -> str:
    table = markdown_table(
        ["Label", "OpenRouter id", "Kind", "Vendor", "Region"],
        [
            [model.label, f"`{model.id}`", _kind_label(model.kind), model.vendor, model.region]
            for model in config.models
        ],
    )
    params, judge = config.params, config.judge
    seed = "none" if params.seed is None else params.seed
    return (
        f"{table}\n\n"
        f"Shared by every evaluated model: temperature {params.temperature}, "
        f"max_tokens {params.max_tokens}, seed {seed}, repetitions {params.repetitions}, "
        f"reasoning effort {params.reasoning_effort or 'not set (each model uses its default)'}, "
        f"require_parameters {str(params.require_parameters).lower()}.\n\n"
        f"Judge, as configured: `{judge.model}` (prompt version {judge.prompt_version}, "
        f"temperature {judge.temperature} requested, which the provider may ignore, "
        f"max_tokens {judge.max_tokens})."
    )


def _accuracy_block(cases: list[Case], rows: list[ResultRow], config: EvaluationConfig) -> str:
    if not rows:
        return f"{NO_RESULTS}."
    names = _display_names(config)
    order = {name: position for position, name in enumerate(names)}
    repetitions = config.params.repetitions
    by_judge = accuracy_by_model(rows, cases, repetitions=repetitions, source="judge")
    judge_scores = {score.model: score for score in by_judge}
    human_scores = sorted(
        accuracy_by_model(rows, cases, repetitions=repetitions, source="human"),
        key=lambda score: order.get(score.model, len(order)),
    )
    headers = ["Model", "Kind"]
    for grader in ("Human", "Judge"):
        headers += [
            f"{grader} {column}" for column in ("graded", "C / P / I", "accuracy", "lenient")
        ]
    table = markdown_table(
        [*headers, "Failed calls"],
        [
            [
                names.get(human.model, human.model),
                _kind_label(human.kind),
                *_score_cells(human),
                *_score_cells(judge_scores[human.model]),
                human.errors,
            ]
            for human in human_scores
        ],
    )
    labels = [f"`{grade.value}`" for grade in GRADE_ORDER]
    return (
        f"{table}\n\n"
        "Graded is out of the answers expected from the model: one per case and repetition. "
        f"Accuracy counts only {labels[0]}; the lenient score also gives {PARTIAL_CREDIT:g} "
        f"points to {labels[1]}. C / P / I are the counts of {labels[0]}, {labels[1]} and "
        f"{labels[2]}. A percentage is shown only when every expected answer of the model has a "
        "grade, so that all models are scored on the same cases. A failed call is not an "
        "answer: it is counted under Failed calls, and the model has no percentage while one "
        "remains. With so few cases, one answer moves a percentage by several points: a small "
        "gap between two models does not show that one is better."
    )


def _score_cells(score: ModelAccuracy) -> list[str]:
    """Return the cells of one grader; the percentages only once the grading is complete."""
    return [
        f"{score.graded} of {score.expected}",
        f"{score.correct} / {score.partial} / {score.incorrect}",
        percent(score.strict_accuracy if score.complete else None),
        percent(score.lenient_score if score.complete else None),
    ]


def _agreement_block(report: AgreementReport, names: dict[str, str]) -> str:
    if report.n == 0:
        return f"{NO_RESULTS}: no answer has been graded by both the author and the judge."
    kappa = (
        "not defined (both graders used one single label)"
        if report.kappa is None
        else decimal(report.kappa)
    )
    matrix = markdown_table(
        ["Human grade", *(grade.value for grade in GRADE_ORDER)],
        [
            [grade.value, *counts]
            for grade, counts in zip(GRADE_ORDER, report.confusion, strict=True)
        ],
    )
    return (
        f"- Answers graded by both the author and the judge: {report.n}\n"
        f"- Raw agreement: {percent(report.raw_agreement)}\n"
        f"- Cohen's kappa: {kappa}\n\n"
        "Confusion matrix (rows: human grade, columns: judge grade):\n\n"
        f"{matrix}\n\n"
        f"{_disagreements(report, names)}"
    )


def _disagreements(report: AgreementReport, names: dict[str, str]) -> str:
    if not report.disagreements:
        return "No disagreements."
    with_repetition = any(item.repetition != 1 for item in report.disagreements)
    headers = ["Case", "Model", *(["Repetition"] if with_repetition else []), "Human", "Judge"]
    table = markdown_table(
        headers,
        [
            [
                item.case_id,
                names.get(item.model, item.model),
                *([item.repetition] if with_repetition else []),
                item.human.value,
                item.judge.value,
            ]
            for item in report.disagreements
        ],
    )
    return (
        "<details>\n"
        f"<summary>Disagreements ({len(report.disagreements)})</summary>\n\n"
        f"{table}\n\n"
        "</details>"
    )


def _display_names(config: EvaluationConfig) -> dict[str, str]:
    """Map what the ``modelo`` column may hold (model id or label) to the label, in config order."""
    names: dict[str, str] = {}
    for model in config.models:
        names[model.id] = model.label
        names[model.label] = model.label
    return names


def _kind_label(kind: str) -> str:
    return kind.replace("_", " ").capitalize()
