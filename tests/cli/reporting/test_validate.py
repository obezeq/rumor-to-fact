from collections.abc import Callable
from pathlib import Path

from typer.testing import CliRunner

from rumor_to_fact.cli.app import app

runner = CliRunner()


def test_an_empty_file_is_reported_as_no_cases_yet(project: Path) -> None:
    result = runner.invoke(app, ["validate"])

    assert result.exit_code == 0
    assert "No cases yet" in result.output


def test_a_valid_dataset_passes(project: Path, write_cases: Callable[..., None]) -> None:
    write_cases(project / "casos.csv", 15)

    result = runner.invoke(app, ["validate"])

    assert result.exit_code == 0
    assert "15 cases checked: 0 errors, 0 warnings." in result.output


def test_errors_are_printed_and_exit_with_one(
    project: Path, write_cases: Callable[..., None]
) -> None:
    write_cases(project / "casos.csv", 3)

    result = runner.invoke(app, ["validate"])

    assert result.exit_code == 1
    assert "error: the assignment asks for 15 to 20 cases; found 3" in result.output
    assert "3 cases checked: 1 error, 0 warnings." in result.output


def test_warnings_alone_exit_with_zero(project: Path, write_cases: Callable[..., None]) -> None:
    write_cases(project / "casos.csv", 15, criterio="La respuesta es buena.")

    result = runner.invoke(app, ["validate"])

    assert result.exit_code == 0
    assert result.output.count("warning: case") == 15
    assert "15 cases checked: 0 errors, 15 warnings." in result.output


def test_an_unreadable_file_is_an_error(project: Path) -> None:
    (project / "casos.csv").write_text("id,entrada\n", encoding="utf-8")

    result = runner.invoke(app, ["validate"])

    assert result.exit_code == 1
    assert "error:" in result.output
    assert "header" in result.output


def test_another_cases_file_can_be_checked(project: Path, write_cases: Callable[..., None]) -> None:
    other = project / "other.csv"
    write_cases(other, 20)

    result = runner.invoke(app, ["validate", "--cases", str(other)])

    assert result.exit_code == 0
    assert "20 cases checked" in result.output
