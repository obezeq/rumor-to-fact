"""The generated README blocks and the marker replacement that keeps them in place."""

import re

from rumor_to_fact.analysis.accuracy import (
    PARTIAL_CREDIT,
    GradeSource,
    ModelAccuracy,
    accuracy_by_model,
)
from rumor_to_fact.analysis.agreement import GRADE_ORDER, AgreementReport, agreement
from rumor_to_fact.domain import Case, ResultRow
from rumor_to_fact.reporting.progress import progress, render_checklist
from rumor_to_fact.reporting.tables import (
    NOT_AVAILABLE,
    decimal,
    escape_cell,
    markdown_table,
    percent,
)
from rumor_to_fact.settings import CaseGroup, EvaluationConfig

BLOCK_NAMES = ("status", "models", "accuracy", "tasks", "agreement")
NO_RESULTS = "No results yet"

_ANY_MARKER = re.compile(r"<!-- AUTO:[\w-]+:(START|END) -->")


class MarkerError(ValueError):
    """A block's markers are missing, repeated or in the wrong order."""


class CaseGroupError(ValueError):
    """A case group of the config names a case that the cases file does not have."""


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
    """Build the generated README blocks from the data, by block name.

    The blocks hold counts, tables and the definitions of the metrics only: the reading
    of the results is the author's and is never generated.

    Raises:
        CaseGroupError: If a case group names a case that is not in ``cases``.
    """
    return {
        "status": render_checklist(progress(cases, rows, config)),
        "models": _models_block(config),
        "accuracy": _accuracy_block(cases, rows, config),
        "tasks": _tasks_block(cases, rows, config),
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
    repetitions = config.params.repetitions
    by_judge = accuracy_by_model(rows, cases, repetitions=repetitions, source="judge")
    judge_scores = {score.model: score for score in by_judge}
    human_scores = _model_scores(cases, rows, config, source="human")
    table = markdown_table(
        ["Model", "Kind", "Correct answers", "Author accuracy", "Judge accuracy"],
        [
            [
                names.get(human.model, human.model),
                _kind_label(human.kind),
                _count([human]),
                _accuracy(human),
                _accuracy(judge_scores[human.model]),
            ]
            for human in human_scores
        ],
    )
    headers = [
        f"{grader} {column}"
        for column in ("lenient", "C / P / I", "graded")
        for grader in ("Author", "Judge")
    ]
    details = markdown_table(
        ["Model", *headers, "Failed calls"],
        [
            [
                names.get(human.model, human.model),
                *(
                    cell
                    for pair in zip(
                        _score_cells(human), _score_cells(judge_scores[human.model]), strict=True
                    )
                    for cell in pair
                ),
                human.errors,
            ]
            for human in human_scores
        ],
    )
    labels = [f"`{grade.value}`" for grade in GRADE_ORDER]
    return (
        f"{table}\n\n"
        f"Correct answers are the ones the author graded {labels[0]}. Accuracy is the share of "
        f"answers graded {labels[0]} by each grader.\n\n"
        + _folded(
            "Lenient scores and counts of each grade",
            f"{details}\n\n"
            f"The lenient score gives 1 point to {labels[0]} and {PARTIAL_CREDIT:g} points to "
            f"{labels[1]}. C / P / I are the counts of {labels[0]}, {labels[1]} and {labels[2]}. "
            "Graded is out of the answers expected from the model.",
        )
    )


def _accuracy(score: ModelAccuracy) -> str:
    """Return the share of correct answers, only once the grading is complete."""
    return percent(score.strict_accuracy if score.complete else None)


def _folded(summary: str, markdown: str) -> str:
    return f"<details>\n<summary>{summary}</summary>\n\n{markdown}\n\n</details>"


def _model_scores(
    cases: list[Case], rows: list[ResultRow], config: EvaluationConfig, *, source: GradeSource
) -> list[ModelAccuracy]:
    """Score every model on one grader's grades, in config order; unknown models go last."""
    order = {name: position for position, name in enumerate(_display_names(config))}
    return sorted(
        accuracy_by_model(rows, cases, repetitions=config.params.repetitions, source=source),
        key=lambda score: order.get(score.model, len(order)),
    )


def _score_cells(score: ModelAccuracy) -> list[str]:
    """Return the detail cells of one grader; the lenient score only once grading is complete."""
    return [
        percent(score.lenient_score if score.complete else None),
        f"{score.correct} / {score.partial} / {score.incorrect}",
        f"{score.graded} of {score.expected}",
    ]


def _tasks_block(cases: list[Case], rows: list[ResultRow], config: EvaluationConfig) -> str:
    groups = config.case_groups
    if not groups:
        return "No case groups are declared in the evaluation config."
    if cases:
        _check_case_groups(groups, cases)
    if not rows:
        return f"{NO_RESULTS}."
    rumour = [group for group in groups if not group.control]
    rumour_ids = [case_id for group in rumour for case_id in group.cases]
    columns = [
        *((_group_heading(group), group.cases) for group in rumour),
        (f"All {len(rumour_ids)} rumour cases", rumour_ids),
        *((_group_heading(group), group.cases) for group in groups if group.control),
    ]
    author = _tasks_table(columns, cases, rows, config, source="human")
    judge = _tasks_table(columns, cases, rows, config, source="judge")
    if author is not None and author == judge:
        parts = [
            f"Author grades:\n\n{author}",
            "The judge grades give the same counts in every cell.",
        ]
    elif author is not None and judge is not None:
        parts = [f"Author grades:\n\n{author}", _folded("Judge grades", judge)]
    else:
        parts = [
            f"{title}: none yet." if table is None else f"{title}:\n\n{table}"
            for title, table in (("Author grades", author), ("Judge grades", judge))
        ]
    if any(NOT_AVAILABLE in part for part in parts):
        parts.append(
            f"{NOT_AVAILABLE}: at least one expected answer is missing, is a failed call or has "
            "no grade from that grader."
        )
    grouped = {case_id for group in groups for case_id in group.cases}
    if ungrouped := [case.id for case in cases if case.id not in grouped]:
        parts.append(f"Cases in no group, not counted here: {_id_ranges(ungrouped)}.")
    return "\n\n".join(parts)


def _tasks_table(
    columns: list[tuple[str, list[int]]],
    cases: list[Case],
    rows: list[ResultRow],
    config: EvaluationConfig,
    *,
    source: GradeSource,
) -> str | None:
    """Render the answers graded correct by one grader, per model and group of cases.

    Returns ``None`` when that grader has graded nothing.
    """
    # One list of scores per column, each with the models in the same order.
    scores = [
        _model_scores([case for case in cases if case.id in ids], rows, config, source=source)
        for _, ids in columns
    ]
    if not any(score.graded for column in scores for score in column):
        return None
    names = _display_names(config)
    body = [
        [names.get(by_group[0].model, by_group[0].model), *(_count([score]) for score in by_group)]
        for by_group in zip(*scores, strict=True)
    ]
    body.append(["All models", *(_count(column) for column in scores)])
    return markdown_table(["Model", *(heading for heading, _ in columns)], body)


def _check_case_groups(groups: list[CaseGroup], cases: list[Case]) -> None:
    known = {case.id for case in cases}
    unknown = [
        f"{case_id} ({group.name})"
        for group in groups
        for case_id in group.cases
        if case_id not in known
    ]
    if unknown:
        raise CaseGroupError(
            f"case_groups in the evaluation config names cases that are not in the cases file: "
            f"{', '.join(unknown)}"
        )


def _count(scores: list[ModelAccuracy]) -> str:
    """Return the correct answers out of the expected ones, only once all of them are graded."""
    if not all(score.complete for score in scores):
        return NOT_AVAILABLE
    return f"{sum(score.correct for score in scores)} of {sum(score.expected for score in scores)}"


def _group_heading(group: CaseGroup) -> str:
    return f"{escape_cell(group.name)} ({_id_ranges(group.cases)})"


def _id_ranges(ids: list[int]) -> str:
    """Write case ids in order, with consecutive ones as a range: ``1, 3-5``."""
    ranges: list[list[int]] = []
    for case_id in sorted(ids):
        if ranges and case_id == ranges[-1][-1] + 1:
            ranges[-1].append(case_id)
        else:
            ranges.append([case_id])
    return ", ".join(
        str(group[0]) if len(group) == 1 else f"{group[0]}-{group[-1]}" for group in ranges
    )


def _agreement_block(report: AgreementReport, names: dict[str, str]) -> str:
    if report.n == 0:
        return f"{NO_RESULTS}: no answer has been graded by both the author and the judge."
    kappa = (
        "not defined (both graders used one single label)"
        if report.kappa is None
        else decimal(report.kappa)
    )
    matrix = markdown_table(
        ["Author grade", *(grade.value for grade in GRADE_ORDER)],
        [
            [grade.value, *counts]
            for grade, counts in zip(GRADE_ORDER, report.confusion, strict=True)
        ],
    )
    return (
        f"- Answers graded by both the author and the judge: {report.n}\n"
        f"- Raw agreement: {percent(report.raw_agreement)}\n"
        f"- Cohen's kappa: {kappa}\n\n"
        "Confusion matrix (rows: author grade, columns: judge grade):\n\n"
        f"{matrix}\n\n"
        f"{_disagreements(report, names)}"
    )


def _disagreements(report: AgreementReport, names: dict[str, str]) -> str:
    if not report.disagreements:
        return "No disagreements."
    with_repetition = any(item.repetition != 1 for item in report.disagreements)
    headers = ["Case", "Model", *(["Repetition"] if with_repetition else []), "Author", "Judge"]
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
    return _folded(f"Disagreements ({len(report.disagreements)})", table)


def _display_names(config: EvaluationConfig) -> dict[str, str]:
    """Map what the ``modelo`` column may hold (model id or label) to the label, in config order."""
    names: dict[str, str] = {}
    for model in config.models:
        names[model.id] = model.label
        names[model.label] = model.label
    return names


def _kind_label(kind: str) -> str:
    return kind.replace("_", " ").capitalize()
