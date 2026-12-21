from pathlib import Path

import pytest

from rumor_to_fact.domain import DRY_RUN_PREFIX, Grade, ResultRow
from rumor_to_fact.evaluation.merging import backup_results, merge_run


def row(respuesta: str, *, case: int = 1, run: str = "run-1", **grades: object) -> ResultRow:
    return ResultRow(
        id=case,
        modelo="vendor/model",
        tipo_modelo="small",
        respuesta=respuesta,
        ejecucion=run,
        **grades,  # type: ignore[arg-type]
    )


GRADED = row(
    "Una respuesta.",
    correccion=Grade.PARTIAL,
    justificacion="Justificación de prueba.",
    correccion_juez=Grade.CORRECT,
    justificacion_juez="Cumple el criterio.",
)


def test_an_unchanged_answer_keeps_its_grades() -> None:
    outcome = merge_run([GRADED], [row("Una respuesta.", run="run-2")])

    assert outcome.rows == [GRADED.model_copy(update={"ejecucion": "run-2"})]
    assert outcome.kept_answers == 0
    assert outcome.cleared_grades == 0


def test_a_failed_call_never_replaces_a_stored_answer() -> None:
    outcome = merge_run([GRADED], [row("[ERROR: HTTP 503]", run="run-2")])

    assert outcome.rows == [GRADED]
    assert outcome.kept_answers == 1
    assert outcome.cleared_grades == 0


def test_a_failed_call_is_stored_when_there_is_no_answer_yet() -> None:
    outcome = merge_run([], [row("[ERROR: HTTP 503]")])

    assert [stored.respuesta for stored in outcome.rows] == ["[ERROR: HTTP 503]"]
    assert outcome.kept_answers == 0


def test_a_failed_call_replaces_an_older_failure() -> None:
    outcome = merge_run([row("[ERROR: HTTP 503]")], [row("[ERROR: empty response]", run="run-2")])

    assert [(stored.respuesta, stored.ejecucion) for stored in outcome.rows] == [
        ("[ERROR: empty response]", "run-2")
    ]
    assert outcome.kept_answers == 0


def test_an_answer_replaces_a_stored_failure() -> None:
    outcome = merge_run([row("[ERROR: HTTP 503]")], [row("Ahora sí.", run="run-2")])

    assert [stored.respuesta for stored in outcome.rows] == ["Ahora sí."]


@pytest.mark.parametrize(
    "fresh_answer",
    [
        "Otra respuesta.",
        "Una respuesta. ",
        "Una respuesta.\r\n",
        "Una respuesta\u0301.",
    ],
)
def test_a_graded_row_is_never_replaced_by_a_different_answer(fresh_answer: str) -> None:
    outcome = merge_run([GRADED], [row(fresh_answer, run="run-2")])

    assert outcome.rows == [GRADED]
    assert outcome.kept_graded == 1
    assert (outcome.cleared_grades, outcome.cleared_judge_grades) == (0, 0)


def test_a_graded_failure_is_not_replaced_either() -> None:
    graded_failure = row("[ERROR: HTTP 429]", correccion=Grade.INCORRECT)

    outcome = merge_run([graded_failure], [row("[ERROR: timeout]", run="run-2")])

    assert outcome.rows == [graded_failure]
    assert outcome.kept_graded == 1


def test_replace_graded_lets_a_changed_answer_in_and_counts_what_it_cleared() -> None:
    outcome = merge_run([GRADED], [row("Otra respuesta.", run="run-2")], replace_graded=True)

    assert outcome.rows == [row("Otra respuesta.", run="run-2")]
    assert outcome.kept_graded == 0
    assert (outcome.cleared_grades, outcome.cleared_judge_grades) == (1, 1)


def test_a_judge_only_grade_is_cleared_by_a_changed_answer_and_counted() -> None:
    judged_only = row("Una respuesta.", correccion_juez=Grade.CORRECT)

    outcome = merge_run([judged_only], [row("Otra respuesta.", run="run-2")])

    assert outcome.rows == [row("Otra respuesta.", run="run-2")]
    assert (outcome.cleared_grades, outcome.cleared_judge_grades) == (0, 1)


def test_a_placeholder_never_replaces_a_stored_answer_or_failure() -> None:
    stored = [row("Una respuesta."), row("[ERROR: HTTP 503]", case=2)]
    fresh = [
        row(f"{DRY_RUN_PREFIX} x", run="run-2"),
        row(f"{DRY_RUN_PREFIX} x", case=2, run="run-2"),
    ]

    outcome = merge_run(stored, fresh)

    assert outcome.rows == stored
    assert outcome.kept_answers == 2


def test_a_placeholder_replaces_an_older_placeholder() -> None:
    outcome = merge_run([row(f"{DRY_RUN_PREFIX} x")], [row(f"{DRY_RUN_PREFIX} x", run="run-2")])

    assert [stored.ejecucion for stored in outcome.rows] == ["run-2"]


def test_outcomes_of_successive_merges_add_up() -> None:
    first = merge_run([GRADED], [row("Otra respuesta.", run="run-2")])
    second = merge_run(first.rows, [row("[ERROR: HTTP 503]", run="run-2")])

    total = first.then(second)

    assert total.rows == second.rows
    assert (total.kept_graded, total.kept_answers) == (1, 1)


def test_rows_that_were_not_run_again_are_kept() -> None:
    other = row("De otro caso.", case=2, correccion=Grade.INCORRECT)

    outcome = merge_run([GRADED, other], [row("Una respuesta.", run="run-2")])

    assert other in outcome.rows
    assert len(outcome.rows) == 2


def test_backup_copies_the_results_file_byte_for_byte(tmp_path: Path) -> None:
    source = tmp_path / "resultados.csv"
    source.write_bytes('id,respuesta\n1,"«canción», dijo"\n'.encode())
    target = tmp_path / "data" / "runs" / "run-2.resultados-before.csv"

    backup_results(source, target)

    assert target.read_bytes() == source.read_bytes()
