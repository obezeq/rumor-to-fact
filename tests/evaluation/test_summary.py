from pathlib import Path

from rumor_to_fact.domain import ResultRow
from rumor_to_fact.evaluation.merging import MergeOutcome
from rumor_to_fact.evaluation.paths import RunPaths
from rumor_to_fact.evaluation.summary import describe_run

PATHS = RunPaths(results=Path("out") / "resultados.csv", data_dir=Path("out") / "data")


def row(respuesta: str, case: int = 1) -> ResultRow:
    return ResultRow(id=case, modelo="vendor/model", tipo_modelo="small", respuesta=respuesta)


FRESH = [row("Una respuesta."), row("[ERROR: empty response]", case=2)]


def describe(**counts: int) -> list[str]:
    outcome = MergeOutcome(rows=[*FRESH, row("De antes.", case=3)], **counts)
    return describe_run("run-1", FRESH, outcome, PATHS)


def test_a_clean_run_reports_the_counts_and_the_files() -> None:
    assert describe() == [
        "Run run-1: 2 calls, 1 failed.",
        f"Results:  {PATHS.results} (3 rows)",
        f"Raw log:  {PATHS.raw_log('run-1')}",
        f"Manifest: {PATHS.manifest('run-1')}",
    ]


def test_cleared_grades_are_a_warning_that_names_the_backup() -> None:
    lines = describe(cleared_grades=2)

    assert lines[1] == (
        "WARNING: 2 graded answer(s) were replaced and lost their grade; the previous results "
        f"were copied to {PATHS.backup('run-1')}"
    )
    assert len(lines) == 5


def test_kept_answers_are_mentioned() -> None:
    lines = describe(kept_answers=3)

    assert lines[1] == (
        "3 failed call(s) or placeholder(s) did not replace the answers already stored."
    )
    assert len(lines) == 5


def test_graded_rows_that_were_kept_are_mentioned_with_the_way_to_replace_them() -> None:
    lines = describe(kept_graded=4)

    assert lines[1] == (
        "4 graded row(s) kept their stored answer and grades; the new answers are in the raw "
        "log only (use --replace-graded to replace them)."
    )
    assert len(lines) == 5


def test_cleared_judge_grades_are_a_warning_that_names_the_backup() -> None:
    lines = describe(cleared_judge_grades=2)

    assert lines[1] == (
        "WARNING: 2 answer(s) changed and lost their judge grade; the previous results "
        f"were copied to {PATHS.backup('run-1')}"
    )


def test_truncated_answers_are_counted_apart() -> None:
    fresh = [row("[ERROR: truncated at max_tokens]"), row("[ERROR: HTTP 503]", case=2)]
    outcome = MergeOutcome(rows=fresh)

    lines = describe_run("run-1", fresh, outcome, PATHS)

    assert lines[0] == "Run run-1: 2 calls, 2 failed (1 truncated at max_tokens)."
