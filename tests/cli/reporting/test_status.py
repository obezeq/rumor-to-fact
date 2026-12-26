from collections.abc import Callable
from pathlib import Path

from typer.testing import CliRunner

from rumor_to_fact.cli.app import app
from rumor_to_fact.domain import Grade, ResultRow
from rumor_to_fact.storage.results import write_results

runner = CliRunner()


def row(case_id: int, modelo: str, human: Grade | None = None, respuesta: str = "r") -> ResultRow:
    return ResultRow(
        id=case_id, modelo=modelo, tipo_modelo="small", respuesta=respuesta, correccion=human
    )


def test_an_empty_project_shows_everything_pending(project: Path) -> None:
    result = runner.invoke(app, ["status"])

    assert result.exit_code == 0
    assert result.output.splitlines() == [
        "- [ ] Cases written: 0 (the assignment asks for 15 to 20)",
        "- [ ] Responses collected: 0 (no cases written yet)",
        "- [ ] Author grades: 0 (no answers to grade yet)",
        "- [ ] Judge grades: 0 (no answers to grade yet)",
    ]


def test_the_checklist_shows_real_counts(project: Path, write_cases: Callable[..., None]) -> None:
    write_cases(project / "casos.csv", 15)
    write_results(
        project / "resultados.csv",
        [
            row(1, "vendor/large", Grade.CORRECT),
            row(1, "other/small", respuesta="[ERROR: HTTP 500]"),
            row(2, "vendor/large"),
        ],
    )

    result = runner.invoke(app, ["status"])

    assert result.exit_code == 0
    assert result.output.splitlines() == [
        "- [x] Cases written: 15 (the assignment asks for 15 to 20)",
        "- [ ] Responses collected: 2 of 30 (1 failed call)",
        "- [ ] Author grades: 1 of 2",
        "- [ ] Judge grades: 0 of 2",
    ]


def test_other_files_can_be_given(project: Path, write_cases: Callable[..., None]) -> None:
    cases = project / "demo.csv"
    results = project / "demo_results.csv"
    write_cases(cases, 5)
    write_results(results, [row(1, "vendor/large", Grade.CORRECT)])

    result = runner.invoke(
        app,
        ["status", "--cases", str(cases), "--results", str(results)],
    )

    assert result.exit_code == 0
    assert "- [ ] Cases written: 5 (the assignment asks for 15 to 20)" in result.output
    assert "- [ ] Responses collected: 1 of 10" in result.output


def test_a_broken_results_file_is_an_error(project: Path) -> None:
    (project / "resultados.csv").write_text("id,modelo\n", encoding="utf-8")

    result = runner.invoke(app, ["status"])

    assert result.exit_code == 1
    assert "error:" in result.output


def test_a_missing_config_is_an_error(project: Path) -> None:
    result = runner.invoke(app, ["status", "--config", str(project / "missing.toml")])

    assert result.exit_code == 1
    assert "config file not found" in result.output
