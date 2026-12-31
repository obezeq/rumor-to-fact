import json
from collections.abc import Callable
from pathlib import Path

import pytest
from typer.testing import CliRunner

from rumor_to_fact.cli.app import app
from rumor_to_fact.domain import Grade, ResultRow
from rumor_to_fact.storage.results import write_results

runner = CliRunner()

README = """# Project

Written by the author — «no tocar».

<!-- AUTO:status:START -->
<!-- AUTO:status:END -->

## Models

<!-- AUTO:models:START -->
stale
<!-- AUTO:models:END -->

## Results

<!-- AUTO:accuracy:START -->
<!-- AUTO:accuracy:END -->

<!-- AUTO:tasks:START -->
<!-- AUTO:tasks:END -->

<!-- AUTO:agreement:START -->
<!-- AUTO:agreement:END -->

Closing words by the author.
"""


def row(case_id: int, modelo: str, human: Grade | None, judge: Grade | None) -> ResultRow:
    return ResultRow(
        id=case_id,
        modelo=modelo,
        tipo_modelo="large_commercial" if modelo == "vendor/large" else "small",
        respuesta="respuesta",
        correccion=human,
        correccion_juez=judge,
    )


@pytest.fixture
def readme(project: Path) -> Path:
    path = project / "README.md"
    path.write_text(README, encoding="utf-8")
    return path


def test_report_fills_the_blocks_in_place(readme: Path) -> None:
    result = runner.invoke(app, ["report"])

    text = readme.read_text(encoding="utf-8")
    assert result.exit_code == 0
    assert "Updated" in result.output
    assert "- [ ] Cases written: 0 (the assignment asks for 15 to 20)" in text
    assert "| Large | `vendor/large` | Large commercial | Vendor | USA |" in text
    assert "stale" not in text


def test_report_on_empty_data_says_no_results_yet(readme: Path) -> None:
    result = runner.invoke(app, ["report"])

    text = readme.read_text(encoding="utf-8")
    assert result.exit_code == 0
    assert text.count("No results yet") == 2


def test_report_shows_the_results(
    readme: Path, project: Path, write_cases: Callable[..., None]
) -> None:
    write_cases(project / "casos.csv", 15)
    write_results(
        project / "resultados.csv",
        [
            *(row(n, "vendor/large", Grade.CORRECT, Grade.CORRECT) for n in range(1, 16)),
            row(1, "other/small", Grade.INCORRECT, Grade.PARTIAL),
        ],
    )

    result = runner.invoke(app, ["report"])

    text = readme.read_text(encoding="utf-8")
    assert result.exit_code == 0
    assert "- [x] Cases written: 15 (the assignment asks for 15 to 20)" in text
    assert "| Large | Large commercial | 15 of 15 | 100.0% | 100.0% |" in text
    assert "| Small | Small | n/a | n/a | n/a |" in text
    assert "| Small | n/a | n/a | 0 / 0 / 1 |" in text
    assert "- Raw agreement: 93.8%" in text
    assert "<summary>Disagreements (1)</summary>" in text


def test_report_keeps_the_text_outside_the_blocks_byte_for_byte(readme: Path) -> None:
    runner.invoke(app, ["report"])

    text = readme.read_bytes().decode("utf-8")
    assert text.startswith("# Project\n\nWritten by the author — «no tocar».\n\n<!-- AUTO:status")
    assert text.endswith("<!-- AUTO:agreement:END -->\n\nClosing words by the author.\n")
    assert "\n## Models\n\n<!-- AUTO:models:START -->" in text


def test_report_is_idempotent(readme: Path) -> None:
    runner.invoke(app, ["report"])
    first = readme.read_bytes()

    result = runner.invoke(app, ["report"])

    assert result.exit_code == 0
    assert "up to date" in result.output
    assert readme.read_bytes() == first


def test_check_exits_with_one_when_the_readme_is_out_of_date(readme: Path) -> None:
    result = runner.invoke(app, ["report", "--check"])

    assert result.exit_code == 1
    assert "out of date" in result.output
    assert readme.read_text(encoding="utf-8") == README


def test_check_exits_with_zero_when_the_readme_is_up_to_date(readme: Path) -> None:
    runner.invoke(app, ["report"])

    result = runner.invoke(app, ["report", "--check"])

    assert result.exit_code == 0
    assert "up to date" in result.output


def test_check_notices_new_data(readme: Path, project: Path) -> None:
    runner.invoke(app, ["report"])
    write_results(project / "resultados.csv", [row(1, "vendor/large", Grade.CORRECT, None)])

    result = runner.invoke(app, ["report", "--check"])

    assert result.exit_code == 1


@pytest.mark.parametrize("arguments", [["report"], ["report", "--check"]])
def test_a_readme_without_markers_is_reported_and_left_alone(
    project: Path, arguments: list[str]
) -> None:
    path = project / "README.md"
    path.write_text("# Project\n\nNo generated blocks here.\n", encoding="utf-8")

    result = runner.invoke(app, arguments)

    assert result.exit_code == 0
    assert "no AUTO markers yet" in result.output
    assert path.read_text(encoding="utf-8") == "# Project\n\nNo generated blocks here.\n"


def test_a_readme_with_only_some_markers_fails_loudly(project: Path) -> None:
    path = project / "README.md"
    partial = "<!-- AUTO:status:START -->\n<!-- AUTO:status:END -->\n"
    path.write_text(partial, encoding="utf-8")

    result = runner.invoke(app, ["report"])

    assert result.exit_code == 1
    assert "AUTO:models:START" in result.output
    assert path.read_text(encoding="utf-8") == partial


def test_a_missing_readme_is_an_error(project: Path) -> None:
    result = runner.invoke(app, ["report"])

    assert result.exit_code == 1
    assert "README.md" in result.output


def test_a_broken_cases_file_is_an_error(readme: Path, project: Path) -> None:
    (project / "casos.csv").write_text("wrong,header\n", encoding="utf-8")

    result = runner.invoke(app, ["report"])

    assert result.exit_code == 1
    assert "error:" in result.output
    assert readme.read_text(encoding="utf-8") == README


def test_a_case_group_with_an_unknown_case_is_an_error(
    readme: Path, project: Path, write_cases: Callable[..., None]
) -> None:
    write_cases(project / "casos.csv", 2)
    config = project / "config" / "evaluation.toml"
    group = '\n[[case_groups]]\nname = "Group"\ncases = [2, 3]\n'
    config.write_text(config.read_text(encoding="utf-8") + group, encoding="utf-8")

    result = runner.invoke(app, ["report"])

    assert result.exit_code == 1
    assert "error:" in result.output
    assert "3 (Group)" in result.output
    assert readme.read_text(encoding="utf-8") == README


def test_another_readme_can_be_given(project: Path) -> None:
    other = project / "OTHER.md"
    other.write_text(README, encoding="utf-8")

    result = runner.invoke(app, ["report", "--readme", str(other)])

    assert result.exit_code == 0
    assert "stale" not in other.read_text(encoding="utf-8")


def test_evidence_says_when_there_are_no_runs(project: Path) -> None:
    result = runner.invoke(app, ["evidence"])

    assert result.exit_code == 0
    assert "No runs yet" in result.output
    assert not (project / "docs" / "evidence").exists()


def test_evidence_writes_the_summaries(project: Path) -> None:
    raw = project / "data" / "raw"
    raw.mkdir(parents=True)
    record = {"model": "vendor/large", "prompt_tokens": 10, "completion_tokens": 5}
    (raw / "run-1.jsonl").write_text(f"{json.dumps(record)}\n", encoding="utf-8")

    result = runner.invoke(app, ["evidence"])

    out = project / "docs" / "evidence"
    assert result.exit_code == 0
    assert "Wrote 2 files" in result.output
    assert sorted(path.name for path in out.iterdir()) == ["run-1.md", "runs.md"]


def test_evidence_reports_an_unreadable_manifest(project: Path) -> None:
    runs = project / "data" / "runs"
    runs.mkdir(parents=True)
    (runs / "run-1.json").write_text("{broken", encoding="utf-8")

    result = runner.invoke(app, ["evidence"])

    assert result.exit_code == 1
    assert "error:" in result.output
    assert "run-1.json" in result.output
