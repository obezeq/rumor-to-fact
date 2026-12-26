from pathlib import Path

from typer.testing import CliRunner

from rumor_to_fact.cli.app import app
from rumor_to_fact.domain import Grade, ResultRow
from rumor_to_fact.storage.results import write_results

C, P, I = Grade.CORRECT, Grade.PARTIAL, Grade.INCORRECT  # noqa: E741

runner = CliRunner()


def rows(humans: list[Grade | None], judges: list[Grade | None]) -> list[ResultRow]:
    return [
        ResultRow(
            id=index,
            modelo="vendor/large",
            tipo_modelo="large_commercial",
            respuesta="respuesta",
            correccion=human,
            correccion_juez=judge,
        )
        for index, (human, judge) in enumerate(zip(humans, judges, strict=True), start=1)
    ]


def variant(project: Path, name: str, judges: list[Grade | None]) -> str:
    path = project / f"resultados_{name}.csv"
    write_results(path, rows([None] * len(judges), judges))
    return f"{name}={path}"


def test_the_variants_are_scored_and_the_winner_is_named(project: Path) -> None:
    write_results(project / "resultados.csv", rows([C, P, I, C] * 3, [None] * 12))
    v1 = variant(project, "v1", [C, I, I, I] * 3)
    v2 = variant(project, "v2", [C, P, I, C] * 3)

    result = runner.invoke(app, ["ab-judge", "--variant", v1, "--variant", v2])

    assert result.exit_code == 0
    assert "| Variant | Coverage | Compared | Agreement | Kappa |" in result.output
    assert "| v1 | 100.0% | 12 | 50.0% | 0.27 |" in result.output
    assert "| v2 | 100.0% | 12 | 100.0% | 1.00 |" in result.output
    assert "Winner: v2 (closest to the author grades" in result.output
    assert "Answers the variants graded differently: 6" in result.output
    assert "| Case | Model | Author | v1 | v2 |" in result.output
    assert "| 2 | vendor/large | parcialmente correcta | incorrecta | parcialmente correcta |" in (
        result.output
    )
    assert "| 4 | vendor/large | correcta | incorrecta | correcta |" in result.output


def test_a_variant_that_left_answers_ungraded_cannot_win(project: Path) -> None:
    write_results(project / "resultados.csv", rows([C, I] * 6, [None] * 12))
    v1 = variant(project, "v1", [C, C] * 6)
    v2 = variant(project, "v2", [C, I] * 5 + [None, None])

    result = runner.invoke(app, ["ab-judge", "--variant", v1, "--variant", v2])

    assert result.exit_code == 0
    assert "| v2 | 83.3% | 10 | 100.0% | 1.00 |" in result.output
    assert "No winner: the variants did not grade the same answers" in result.output


def test_too_few_common_answers_have_no_winner(project: Path) -> None:
    write_results(project / "resultados.csv", rows([C, P, I, C], [None] * 4))
    v1 = variant(project, "v1", [C, I, I, I])
    v2 = variant(project, "v2", [C, P, I, C])

    result = runner.invoke(app, ["ab-judge", "--variant", v1, "--variant", v2])

    assert result.exit_code == 0
    assert "No winner: only 4 answers were graded" in result.output


def test_a_tie_has_no_winner(project: Path) -> None:
    write_results(project / "resultados.csv", rows([C, I] * 5, [None] * 10))
    v1 = variant(project, "v1", [C, I] * 5)
    v2 = variant(project, "v2", [C, I] * 5)

    result = runner.invoke(app, ["ab-judge", "--variant", v1, "--variant", v2])

    assert result.exit_code == 0
    assert "No winner: the best variants tie." in result.output
    assert "Answers the variants graded differently: 0" in result.output


def test_empty_results_are_reported_without_failing(project: Path) -> None:
    v1 = variant(project, "v1", [])

    result = runner.invoke(app, ["ab-judge", "--variant", v1])

    assert result.exit_code == 0
    assert "No results yet" in result.output


def test_results_without_author_grades_are_reported_without_failing(project: Path) -> None:
    write_results(project / "resultados.csv", rows([None, None], [None, None]))
    v1 = variant(project, "v1", [C, I])

    result = runner.invoke(app, ["ab-judge", "--variant", v1])

    assert result.exit_code == 0
    assert "No results yet: no answer has both an author grade" in result.output


def test_another_main_results_file_can_be_given(project: Path) -> None:
    main = project / "main.csv"
    write_results(main, rows([C, I], [None, None]))
    v1 = variant(project, "v1", [C, C])

    result = runner.invoke(app, ["ab-judge", "--results", str(main), "--variant", v1])

    assert result.exit_code == 0
    assert "| v1 | 100.0% | 2 | 50.0% | 0.00 |" in result.output


def test_a_variant_must_be_given(project: Path) -> None:
    result = runner.invoke(app, ["ab-judge"])

    assert result.exit_code == 2


def test_a_variant_without_a_name_is_rejected(project: Path) -> None:
    result = runner.invoke(app, ["ab-judge", "--variant", "resultados_v1.csv"])

    assert result.exit_code == 2


def test_a_repeated_variant_name_is_rejected(project: Path) -> None:
    v1 = variant(project, "v1", [])

    result = runner.invoke(app, ["ab-judge", "--variant", v1, "--variant", v1])

    assert result.exit_code == 2


def test_a_missing_variant_file_is_an_error(project: Path) -> None:
    missing = project / "nowhere.csv"

    result = runner.invoke(app, ["ab-judge", "--variant", f"v1={missing}"])

    assert result.exit_code == 1
    assert "nowhere.csv" in result.output


def test_a_broken_variant_file_is_an_error(project: Path) -> None:
    broken = project / "broken.csv"
    broken.write_text("id,modelo\n", encoding="utf-8")

    result = runner.invoke(app, ["ab-judge", "--variant", f"v1={broken}"])

    assert result.exit_code == 1
    assert "error:" in result.output
