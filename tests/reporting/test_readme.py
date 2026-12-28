from pathlib import Path

import pytest

from rumor_to_fact.domain import Case, Grade, ModelKind, ModelSpec, ResultRow, RunParams
from rumor_to_fact.reporting.readme import (
    BLOCK_NAMES,
    CaseGroupError,
    MarkerError,
    build_readme_blocks,
    has_markers,
    render_block,
    render_blocks,
)
from rumor_to_fact.settings import CaseGroup, EvaluationConfig, JudgeConfig

C, P, I = Grade.CORRECT, Grade.PARTIAL, Grade.INCORRECT  # noqa: E741

LARGE = ModelSpec(
    id="vendor/large",
    label="Large",
    kind=ModelKind.LARGE_COMMERCIAL,
    vendor="Vendor",
    region="USA",
)
SMALL = ModelSpec(
    id="other/small", label="Small", kind=ModelKind.SMALL, vendor="Other", region="Europe"
)

DOCUMENT = """# Title

Intro written by the author.

<!-- AUTO:status:START -->
old status
<!-- AUTO:status:END -->

Text between blocks.

<!-- AUTO:accuracy:START -->
<!-- AUTO:accuracy:END -->
"""


def config(*models: ModelSpec, seed: int | None = 7) -> EvaluationConfig:
    return EvaluationConfig(
        system_prompt_file=Path("config/prompts/system.txt"),
        params=RunParams(seed=seed),
        models=list(models or (LARGE, SMALL)),
        judge=JudgeConfig(model="third/judge"),
    )


def case(case_id: int) -> Case:
    return Case(id=case_id, entrada="e", respuesta_esperada="r", criterio="c", fenomeno="f")


def cases(count: int) -> list[Case]:
    return [case(number) for number in range(1, count + 1)]


def row(
    case_id: int,
    spec: ModelSpec,
    human: Grade | None = None,
    judge: Grade | None = None,
    *,
    respuesta: str = "respuesta",
    repeticion: int = 1,
) -> ResultRow:
    return ResultRow(
        id=case_id,
        modelo=spec.id,
        tipo_modelo=spec.kind.value,
        repeticion=repeticion,
        respuesta=respuesta,
        correccion=human,
        correccion_juez=judge,
    )


# --- render_block -----------------------------------------------------------------------


def test_render_block_replaces_only_the_text_between_its_markers() -> None:
    result = render_block("status", "new status", DOCUMENT)

    assert result == DOCUMENT.replace("old status", "\nnew status\n")


def test_render_block_fills_an_empty_block() -> None:
    result = render_block("accuracy", "| table |", DOCUMENT)

    assert "<!-- AUTO:accuracy:START -->\n\n| table |\n\n<!-- AUTO:accuracy:END -->\n" in result
    assert "old status" in result


def test_render_block_is_idempotent() -> None:
    once = render_block("status", "new status\n\nsecond paragraph\n", DOCUMENT)
    twice = render_block("status", "new status\n\nsecond paragraph\n", once)

    assert twice == once


def test_render_block_fails_loudly_on_a_missing_marker() -> None:
    with pytest.raises(MarkerError, match="AUTO:models:START"):
        render_block("models", "text", DOCUMENT)


def test_render_block_fails_when_the_end_marker_is_missing() -> None:
    document = "<!-- AUTO:status:START -->\ntext\n"

    with pytest.raises(MarkerError, match="AUTO:status:END"):
        render_block("status", "new", document)


def test_render_block_fails_when_a_marker_is_repeated() -> None:
    document = DOCUMENT + "<!-- AUTO:status:START -->\n<!-- AUTO:status:END -->\n"

    with pytest.raises(MarkerError, match="2 times"):
        render_block("status", "new", document)


def test_render_block_fails_when_the_markers_are_in_the_wrong_order() -> None:
    document = "<!-- AUTO:status:END -->\ntext\n<!-- AUTO:status:START -->\n"

    with pytest.raises(MarkerError, match="before"):
        render_block("status", "new", document)


def test_render_blocks_fills_every_block() -> None:
    result = render_blocks({"status": "S", "accuracy": "A"}, DOCUMENT)

    assert "<!-- AUTO:status:START -->\n\nS\n\n<!-- AUTO:status:END -->" in result
    assert "<!-- AUTO:accuracy:START -->\n\nA\n\n<!-- AUTO:accuracy:END -->" in result
    assert render_blocks({"status": "S", "accuracy": "A"}, result) == result


def test_render_blocks_fails_when_one_block_has_no_markers() -> None:
    with pytest.raises(MarkerError, match="AUTO:models:START"):
        render_blocks({"status": "S", "models": "M"}, DOCUMENT)


def test_has_markers_detects_any_auto_marker() -> None:
    assert has_markers(DOCUMENT)
    assert not has_markers("# Title\n\n<!-- an ordinary comment -->\n")


# --- build_readme_blocks ----------------------------------------------------------------


def test_every_block_is_built() -> None:
    blocks = build_readme_blocks([], [], config())

    assert tuple(blocks) == BLOCK_NAMES
    assert BLOCK_NAMES == ("status", "models", "accuracy", "tasks", "agreement")


def test_empty_data_gives_a_pending_checklist_and_no_results_yet() -> None:
    blocks = build_readme_blocks([], [], config())

    assert blocks["status"] == (
        "- [ ] Cases written: 0 (the assignment asks for 15 to 20)\n"
        "- [ ] Responses collected: 0 (no cases written yet)\n"
        "- [ ] Author grades: 0 (no answers to grade yet)\n"
        "- [ ] Judge grades: 0 (no answers to grade yet)"
    )
    assert blocks["accuracy"] == "No results yet."
    assert blocks["agreement"].startswith("No results yet")


def test_the_status_block_shows_real_counts() -> None:
    cases = [case(index) for index in range(1, 16)]
    rows = [row(1, LARGE, C, C), row(1, SMALL, I)]

    status = build_readme_blocks(cases, rows, config())["status"]

    assert status.splitlines() == [
        "- [x] Cases written: 15 (the assignment asks for 15 to 20)",
        "- [ ] Responses collected: 2 of 30",
        "- [x] Author grades: 2 of 2",
        "- [ ] Judge grades: 1 of 2",
    ]


def test_the_models_block_lists_the_config() -> None:
    models = build_readme_blocks([], [], config())["models"]

    assert models == (
        "| Label | OpenRouter id | Kind | Vendor | Region |\n"
        "| --- | --- | --- | --- | --- |\n"
        "| Large | `vendor/large` | Large commercial | Vendor | USA |\n"
        "| Small | `other/small` | Small | Other | Europe |\n"
        "\n"
        "Shared by every evaluated model: temperature 0.0, max_tokens 700, seed 7, "
        "repetitions 1, reasoning effort not set (each model uses its default), "
        "require_parameters true.\n"
        "\n"
        "Judge, as configured: `third/judge` (prompt version v2, temperature 0.0 requested, "
        "which the provider may ignore, max_tokens 500)."
    )


def test_the_models_block_names_a_shared_reasoning_effort() -> None:
    params = RunParams(reasoning_effort="low", require_parameters=False)
    configured = config().model_copy(update={"params": params})

    models = build_readme_blocks([], [], configured)["models"]

    assert "reasoning effort low, require_parameters false." in models


def test_the_models_block_says_when_there_is_no_seed() -> None:
    models = build_readme_blocks([], [], config(seed=None))["models"]

    assert "seed none" in models


def test_the_accuracy_block_puts_author_and_judge_side_by_side() -> None:
    rows = [
        row(1, SMALL, C, C),
        row(2, SMALL, P, I),
        row(3, SMALL, I, I),
        row(1, LARGE, C, None),
        row(2, LARGE, None, None),
        row(3, LARGE, None, None, respuesta="[ERROR: HTTP 500]"),
    ]

    lines = build_readme_blocks(cases(3), rows, config())["accuracy"].splitlines()

    assert lines[0] == "| Model | Kind | Correct answers | Author accuracy | Judge accuracy |"
    assert lines[2] == "| Large | Large commercial | n/a | n/a | n/a |"
    assert lines[3] == "| Small | Small | 1 of 3 | 33.3% | 33.3% |"
    assert lines[5] == (
        "Correct answers are the ones the author graded `correcta`. Accuracy is the share of "
        "answers graded `correcta` by each grader."
    )


def test_the_accuracy_block_folds_the_lenient_scores_and_the_counts() -> None:
    rows = [
        row(1, SMALL, C, C),
        row(2, SMALL, P, I),
        row(3, SMALL, I, I),
        row(1, LARGE, C, None),
        row(2, LARGE, None, None),
        row(3, LARGE, None, None, respuesta="[ERROR: HTTP 500]"),
    ]

    block = build_readme_blocks(cases(3), rows, config())["accuracy"]
    folded = block[block.index("<details>") :].splitlines()

    assert folded[1] == "<summary>Lenient scores and counts of each grade</summary>"
    assert folded[3] == (
        "| Model | Author lenient | Judge lenient | Author C / P / I | Judge C / P / I "
        "| Author graded | Judge graded | Failed calls |"
    )
    assert folded[5] == "| Large | n/a | n/a | 1 / 0 / 0 | 0 / 0 / 0 | 1 of 3 | 0 of 3 | 1 |"
    assert folded[6] == "| Small | 50.0% | 33.3% | 1 / 1 / 1 | 1 / 0 / 2 | 3 of 3 | 3 of 3 | 0 |"
    assert "0.5 points" in folded[8]
    assert "Graded is out of the answers expected from the model." in folded[8]
    assert folded[-1] == "</details>"


@pytest.mark.parametrize(
    "missing",
    [[], [row(3, SMALL, respuesta="[ERROR: HTTP 500]")]],
    ids=["never sent", "failed call"],
)
def test_a_model_without_every_case_shows_no_percentage(missing: list[ResultRow]) -> None:
    rows = [row(1, SMALL, C, C), row(2, SMALL, C, C), *missing]

    block = build_readme_blocks(cases(3), rows, config(SMALL))["accuracy"]

    assert "| Small | Small | n/a | n/a | n/a |" in block
    assert "| Small | n/a | n/a | 2 / 0 / 0 | 2 / 0 / 0 | 2 of 3 | 2 of 3 |" in block


def test_the_accuracy_block_handles_a_single_model() -> None:
    rows = [row(1, SMALL, C, C)]

    lines = build_readme_blocks(cases(1), rows, config(SMALL))["accuracy"].splitlines()

    assert [line.split(" | ")[0] for line in lines[2:3]] == ["| Small"]
    assert lines[3] == ""


def test_a_model_that_is_not_in_the_config_is_listed_last_under_its_own_name() -> None:
    gone = ModelSpec(
        id="gone/model", label="Gone", kind=ModelKind.OPEN_WEIGHTS, vendor="Gone", region="USA"
    )
    rows = [row(1, gone, C, C), row(1, SMALL, C, C)]

    lines = build_readme_blocks([], rows, config(SMALL))["accuracy"].splitlines()

    assert lines[2].startswith("| Small | Small |")
    assert lines[3].startswith("| gone/model | Open weights |")


def test_rows_that_name_the_model_by_its_label_are_matched_too() -> None:
    by_label = row(1, SMALL, C, C).model_copy(update={"modelo": "Small"})

    lines = build_readme_blocks([], [by_label], config())["accuracy"].splitlines()

    assert lines[2].startswith("| Small | Small |")


def test_results_without_grades_show_not_available_instead_of_dividing_by_zero() -> None:
    blocks = build_readme_blocks(cases(1), [row(1, SMALL)], config(SMALL))

    assert "| Small | Small | n/a | n/a | n/a |" in blocks["accuracy"]
    assert "| Small | n/a | n/a | 0 / 0 / 0 | 0 / 0 / 0 | 0 of 1 |" in blocks["accuracy"]
    assert blocks["agreement"].startswith("No results yet")


GROUPS = (
    CaseGroup(name="First", cases=[1, 2]),
    CaseGroup(name="Second", cases=[3]),
    CaseGroup(name="Check", cases=[4], control=True),
)


def tasks_block(
    rows: list[ResultRow], *, count: int = 4, groups: tuple[CaseGroup, ...] = GROUPS
) -> str:
    configured = config().model_copy(update={"case_groups": list(groups)})
    return build_readme_blocks(cases(count), rows, configured)["tasks"]


def graded(spec: ModelSpec, *grades: Grade | None) -> list[ResultRow]:
    """One row per case, from case 1, with the opposite judge grade so a mix-up shows."""
    return [
        row(number, spec, grade, I if grade is C else C) for number, grade in enumerate(grades, 1)
    ]


def test_the_tasks_block_counts_the_correct_answers_of_each_grader_per_group() -> None:
    rows = [*graded(SMALL, P, I, C, I), *graded(LARGE, C, C, C, C)]

    assert tasks_block(rows) == (
        "Author grades:\n\n"
        "| Model | First (1-2) | Second (3) | All 3 rumour cases | Check (4) |\n"
        "| --- | --- | --- | --- | --- |\n"
        "| Large | 2 of 2 | 1 of 1 | 3 of 3 | 1 of 1 |\n"
        "| Small | 0 of 2 | 1 of 1 | 1 of 3 | 0 of 1 |\n"
        "| All models | 2 of 4 | 2 of 2 | 4 of 6 | 1 of 2 |\n\n"
        "<details>\n<summary>Judge grades</summary>\n\n"
        "| Model | First (1-2) | Second (3) | All 3 rumour cases | Check (4) |\n"
        "| --- | --- | --- | --- | --- |\n"
        "| Large | 0 of 2 | 0 of 1 | 0 of 3 | 0 of 1 |\n"
        "| Small | 2 of 2 | 0 of 1 | 2 of 3 | 1 of 1 |\n"
        "| All models | 2 of 4 | 0 of 2 | 2 of 6 | 1 of 2 |\n\n"
        "</details>"
    )


def test_the_tasks_block_shows_one_table_when_both_graders_give_the_same_counts() -> None:
    rows = [row(number, SMALL, C, C) for number in range(1, 5)]

    block = tasks_block(rows)

    assert block.startswith("Author grades:\n\n| Model |")
    assert "<summary>Judge grades" not in block
    assert block.endswith("\n\nThe judge grades give the same counts in every cell.")


def test_the_tasks_block_says_when_a_grader_has_graded_nothing() -> None:
    rows = [row(number, SMALL, judge=C) for number in range(1, 5)]

    block = tasks_block(rows)

    assert block.startswith("Author grades: none yet.\n\nJudge grades:\n\n| Model |")
    assert "Author grades:" not in block.removeprefix("Author grades: none yet.")


def test_the_tasks_block_puts_the_controls_last_and_names_separate_ids() -> None:
    groups = (
        CaseGroup(name="Check", cases=[2], control=True),
        CaseGroup(name="Mixed", cases=[4, 1, 3]),
    )

    header = tasks_block(graded(SMALL, C, C, C, C), groups=groups).splitlines()[2]

    assert header == "| Model | Mixed (1, 3-4) | All 3 rumour cases | Check (2) |"


@pytest.mark.parametrize(
    "missing",
    [[], [row(2, SMALL)], [row(2, SMALL, C, C, respuesta="[ERROR: HTTP 500]")]],
    ids=["never sent", "not graded", "failed call"],
)
def test_a_group_without_every_grade_shows_no_count(missing: list[ResultRow]) -> None:
    rows = [row(1, SMALL, C), *missing, row(3, SMALL, C), row(4, SMALL, C)]

    block = tasks_block([*rows, *graded(LARGE, C, C, C, C)])
    lines = block.splitlines()

    assert lines[5] == "| Small | n/a | 1 of 1 | n/a | 1 of 1 |"
    assert lines[6] == "| All models | n/a | 2 of 2 | n/a | 2 of 2 |"
    assert block.endswith(
        "\n\nn/a: at least one expected answer is missing, is a failed call or has no grade from "
        "that grader."
    )


def test_the_tasks_block_expects_every_repetition() -> None:
    configured = config().model_copy(
        update={"case_groups": list(GROUPS[1:2]), "params": RunParams(repetitions=2)}
    )
    rows = [row(3, SMALL, C), row(3, SMALL, I, repeticion=2)]

    lines = build_readme_blocks(cases(3), rows, configured)["tasks"].splitlines()

    assert lines[4] == "| Small | 1 of 2 | 1 of 2 |"


def test_the_tasks_block_names_the_cases_that_are_in_no_group() -> None:
    block = tasks_block(graded(SMALL, C, C, C, C, C, C), count=6)

    assert block.endswith("\n\nCases in no group, not counted here: 5-6.")


def test_the_tasks_block_says_when_there_are_no_groups_or_no_results() -> None:
    no_groups = "No case groups are declared in the evaluation config."

    assert tasks_block(graded(SMALL, C), groups=()) == no_groups
    assert tasks_block([]) == "No results yet."


@pytest.mark.parametrize("rows", [[], graded(SMALL, C, C)], ids=["no results", "results"])
def test_a_group_with_an_unknown_case_is_an_error(rows: list[ResultRow]) -> None:
    with pytest.raises(CaseGroupError, match=r"not in the cases file: 3 \(Second\), 4 \(Check\)"):
        tasks_block(rows, count=2)


def test_the_case_groups_are_not_checked_before_any_case_is_written() -> None:
    assert tasks_block([], count=0) == "No results yet."


def test_the_agreement_block_reports_the_statistics_and_the_matrix() -> None:
    pairs = [(C, C)] * 4 + [(C, P), (P, C), (P, P), (P, I)] + [(I, I)] * 2
    rows = [row(index, SMALL, human, judge) for index, (human, judge) in enumerate(pairs, 1)]

    block = build_readme_blocks([], rows, config(SMALL))["agreement"]

    assert block == (
        "- Answers graded by both the author and the judge: 10\n"
        "- Raw agreement: 70.0%\n"
        "- Cohen's kappa: 0.52\n"
        "\n"
        "Confusion matrix (rows: author grade, columns: judge grade):\n"
        "\n"
        "| Author grade | correcta | parcialmente correcta | incorrecta |\n"
        "| --- | --- | --- | --- |\n"
        "| correcta | 4 | 1 | 0 |\n"
        "| parcialmente correcta | 1 | 1 | 1 |\n"
        "| incorrecta | 0 | 0 | 2 |\n"
        "\n"
        "<details>\n"
        "<summary>Disagreements (3)</summary>\n"
        "\n"
        "| Case | Model | Author | Judge |\n"
        "| --- | --- | --- | --- |\n"
        "| 5 | Small | correcta | parcialmente correcta |\n"
        "| 6 | Small | parcialmente correcta | correcta |\n"
        "| 8 | Small | parcialmente correcta | incorrecta |\n"
        "\n"
        "</details>"
    )


def test_the_agreement_block_says_when_there_are_no_disagreements() -> None:
    rows = [row(1, SMALL, C, C), row(2, SMALL, I, I)]

    block = build_readme_blocks([], rows, config(SMALL))["agreement"]

    assert block.endswith("No disagreements.")
    assert "<details>" not in block


def test_the_agreement_block_explains_an_undefined_kappa() -> None:
    rows = [row(1, SMALL, C, C), row(2, SMALL, C, C)]

    block = build_readme_blocks([], rows, config(SMALL))["agreement"]

    assert "- Cohen's kappa: not defined (both graders used one single label)" in block


def test_disagreements_show_the_repetition_when_there_are_several() -> None:
    rows = [row(1, SMALL, C, C), row(1, SMALL, C, I, repeticion=2)]

    block = build_readme_blocks([], rows, config(SMALL))["agreement"]

    assert "| Case | Model | Repetition | Author | Judge |" in block
    assert "| 1 | Small | 2 | correcta | incorrecta |" in block
