from pathlib import Path

from rumor_to_fact.domain import Grade, ResultRow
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
    justificacion="Falta la atribución.",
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


def test_a_changed_answer_loses_its_grades_and_is_counted() -> None:
    outcome = merge_run([GRADED], [row("Otra respuesta.", run="run-2")])

    assert outcome.rows == [row("Otra respuesta.", run="run-2")]
    assert outcome.cleared_grades == 1


def test_only_human_grades_count_as_cleared() -> None:
    judged_only = row("Una respuesta.", correccion_juez=Grade.CORRECT)

    outcome = merge_run([judged_only], [row("Otra respuesta.", run="run-2")])

    assert outcome.cleared_grades == 0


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
