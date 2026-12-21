import csv
from collections.abc import Callable
from pathlib import Path

import pytest
from typer.testing import CliRunner

from rumor_to_fact.cli.app import app
from rumor_to_fact.domain import CASE_COLUMNS, Grade, ResultRow
from rumor_to_fact.storage.results import read_results, write_results

runner = CliRunner()


def make_row(case_id: int, modelo: str = "acme/zeta-9000", **fields: object) -> ResultRow:
    values: dict[str, object] = {
        "id": case_id,
        "modelo": modelo,
        "tipo_modelo": "kind-sentinel",
        "respuesta": f"Respuesta al caso {case_id}",
        "ejecucion": "run-sentinel",
        **fields,
    }
    return ResultRow.model_validate(values)


def write_cases(path: Path, *case_ids: int) -> None:
    with path.open("w", encoding="utf-8", newline="") as handle:
        writer = csv.writer(handle)
        writer.writerow(CASE_COLUMNS)
        for case_id in case_ids:
            writer.writerow(
                [
                    case_id,
                    f"Entrada de prueba {case_id}",
                    f"Respuesta esperada de prueba {case_id}",
                    f"Criterio de prueba {case_id}",
                    "fenómeno de prueba",
                ]
            )


@pytest.fixture
def results(tmp_path: Path) -> Path:
    return tmp_path / "resultados.csv"


@pytest.fixture
def grade(tmp_path: Path, results: Path) -> Callable[..., tuple[int, str]]:
    """Run ``rtf grade`` on the temporary files, typing ``keys`` on the keyboard."""
    cases = tmp_path / "casos.csv"
    write_cases(cases, 1, 2, 3)

    def run(*arguments: str, keys: str = "") -> tuple[int, str]:
        result = runner.invoke(
            app,
            ["grade", "--results", str(results), "--cases", str(cases), *arguments],
            input=keys,
        )
        return result.exit_code, result.output

    return run


def test_saves_the_grades_typed_by_the_author(
    grade: Callable[..., tuple[int, str]], results: Path
) -> None:
    write_results(results, [make_row(1)])

    exit_code, output = grade(keys="p\nFalta una condición, «creo».\n")

    assert exit_code == 0
    assert read_results(results) == [
        make_row(1, correccion=Grade.PARTIAL, justificacion="Falta una condición, «creo».")
    ]
    assert "Entrada de prueba 1" in output
    assert "Criterio de prueba 1" in output
    assert "Respuesta al caso 1" in output


def test_the_session_is_blind_to_the_model_and_to_the_judge(
    grade: Callable[..., tuple[int, str]], results: Path
) -> None:
    judged = {"correccion_juez": Grade.INCORRECT, "justificacion_juez": "nota-del-juez-sentinel"}
    write_results(results, [make_row(1, **judged), make_row(1, modelo="other/omega-7", **judged)])

    exit_code, output = grade(keys="c\n\ni\n\n")

    assert exit_code == 0
    for hidden in ("acme", "zeta", "omega", "kind-sentinel", "run-sentinel", "nota-del-juez"):
        assert hidden not in output
    assert Grade.INCORRECT.value not in output.split("Answer 1 of 2")[1].split("Grade [")[0]


def test_the_judge_columns_are_written_back_unchanged(
    grade: Callable[..., tuple[int, str]], results: Path
) -> None:
    row = make_row(1, correccion_juez=Grade.INCORRECT, justificacion_juez="Nota del juez.")
    write_results(results, [row])

    grade(keys="c\n\n")

    assert read_results(results) == [row.model_copy(update={"correccion": Grade.CORRECT})]


def test_quitting_keeps_what_was_graded_and_a_new_session_resumes(
    grade: Callable[..., tuple[int, str]], results: Path
) -> None:
    write_results(results, [make_row(1), make_row(2), make_row(3)])

    grade("--seed", "4", keys="c\n\nq\n")
    first = read_results(results)
    exit_code, output = grade("--seed", "4", keys="i\n\ni\n\n")

    assert sum(row.correccion is Grade.CORRECT for row in first) == 1
    assert sum(row.correccion is None for row in first) == 2
    assert exit_code == 0
    assert "Answers to grade: 2" in output
    assert sorted(row.correccion for row in read_results(results) if row.correccion) == [
        Grade.CORRECT,
        Grade.INCORRECT,
        Grade.INCORRECT,
    ]


def test_running_out_of_input_keeps_the_grades_given_so_far(
    grade: Callable[..., tuple[int, str]], results: Path
) -> None:
    write_results(results, [make_row(1), make_row(2)])

    exit_code, _ = grade(keys="c\nnota\n")

    assert exit_code == 0
    assert sorted(str(row.correccion) for row in read_results(results)) == ["None", "correcta"]


def test_all_offers_the_graded_answers_again(
    grade: Callable[..., tuple[int, str]], results: Path
) -> None:
    write_results(results, [make_row(1, correccion=Grade.CORRECT, justificacion="antes")])

    _, without_all = grade(keys="i\nahora\n")
    exit_code, _ = grade("--all", keys="i\nahora\n")

    assert "Nothing to grade" in without_all
    assert exit_code == 0
    assert read_results(results) == [make_row(1, correccion=Grade.INCORRECT, justificacion="ahora")]


def test_the_seed_sets_the_order_in_which_answers_are_offered(
    grade: Callable[..., tuple[int, str]], results: Path
) -> None:
    write_results(results, [make_row(1), make_row(2), make_row(3)])

    orders = {seed: grade("--seed", str(seed), keys="q\n")[1] for seed in range(6)}

    assert len({output.split("Task input:")[1] for output in orders.values()}) > 1
    assert orders[0] == grade("--seed", "0", keys="q\n")[1]


def test_header_only_results_are_not_an_error(
    grade: Callable[..., tuple[int, str]], results: Path
) -> None:
    write_results(results, [])

    exit_code, output = grade()

    assert exit_code == 0
    assert "No results yet" in output


def test_a_broken_results_file_is_a_clear_error(
    grade: Callable[..., tuple[int, str]], results: Path
) -> None:
    results.write_text("not,the,right,header\n", encoding="utf-8")

    exit_code, output = grade()

    assert exit_code == 1
    assert "header" in output


def test_a_judge_grade_saved_during_the_session_is_not_lost(
    grade: Callable[..., tuple[int, str]], results: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    write_results(results, [make_row(1)])
    typed = iter(["c", "Mi nota."])

    def keyboard(prompt: str) -> str:
        judged = make_row(1, correccion_juez=Grade.PARTIAL, justificacion_juez="Mientras tanto.")
        write_results(results, [judged])
        return next(typed)

    monkeypatch.setattr("builtins.input", keyboard)

    exit_code, _ = grade()

    assert exit_code == 0
    assert read_results(results) == [
        make_row(
            1,
            correccion=Grade.CORRECT,
            justificacion="Mi nota.",
            correccion_juez=Grade.PARTIAL,
            justificacion_juez="Mientras tanto.",
        )
    ]


def test_the_help_lists_every_option() -> None:
    result = runner.invoke(app, ["grade", "--help"], env={"COLUMNS": "200", "NO_COLOR": "1"})

    assert result.exit_code == 0
    for option in ("--results", "--cases", "--all", "--seed"):
        assert option in result.output
