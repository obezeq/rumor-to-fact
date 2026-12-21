from pathlib import Path

from rumor_to_fact.domain import Grade, ResultRow
from rumor_to_fact.grading.store import HUMAN_COLUMNS, JUDGE_COLUMNS, ColumnSaver, save_columns
from rumor_to_fact.storage.results import read_results, write_results


def make_row(case_id: int = 1, modelo: str = "vendor/model", **fields: object) -> ResultRow:
    values: dict[str, object] = {
        "id": case_id,
        "modelo": modelo,
        "tipo_modelo": "small",
        "respuesta": f"Respuesta {case_id}",
        "ejecucion": "run-1",
        **fields,
    }
    return ResultRow.model_validate(values)


def test_the_column_groups_are_the_two_halves_of_a_grade() -> None:
    assert HUMAN_COLUMNS == ("correccion", "justificacion")
    assert JUDGE_COLUMNS == ("correccion_juez", "justificacion_juez")


def test_saving_the_human_columns_keeps_judge_grades_written_meanwhile(tmp_path: Path) -> None:
    path = tmp_path / "resultados.csv"
    on_disk = make_row(correccion_juez=Grade.INCORRECT, justificacion_juez="Nota del juez.")
    write_results(path, [on_disk])
    in_memory = make_row(correccion=Grade.CORRECT, justificacion="Mi nota.")

    save_columns(path, [in_memory], HUMAN_COLUMNS)

    assert read_results(path) == [
        make_row(
            correccion=Grade.CORRECT,
            justificacion="Mi nota.",
            correccion_juez=Grade.INCORRECT,
            justificacion_juez="Nota del juez.",
        )
    ]


def test_saving_the_judge_columns_keeps_human_grades_written_meanwhile(tmp_path: Path) -> None:
    path = tmp_path / "resultados.csv"
    write_results(path, [make_row(correccion=Grade.PARTIAL, justificacion="Mi nota.")])
    in_memory = make_row(correccion_juez=Grade.CORRECT, justificacion_juez="Nota del juez.")

    save_columns(path, [in_memory], JUDGE_COLUMNS)

    assert read_results(path) == [
        make_row(
            correccion=Grade.PARTIAL,
            justificacion="Mi nota.",
            correccion_juez=Grade.CORRECT,
            justificacion_juez="Nota del juez.",
        )
    ]


def test_a_grade_is_not_saved_onto_an_answer_that_changed_meanwhile(tmp_path: Path) -> None:
    path = tmp_path / "resultados.csv"
    replaced = make_row(respuesta="Otra respuesta, de una ejecución nueva")
    write_results(path, [replaced])
    in_memory = make_row(correccion=Grade.CORRECT, justificacion="Sobre el texto antiguo.")

    save_columns(path, [in_memory], HUMAN_COLUMNS)

    assert read_results(path) == [replaced]


def test_rows_are_matched_by_case_model_and_repetition(tmp_path: Path) -> None:
    path = tmp_path / "resultados.csv"
    stored = [make_row(1), make_row(1, modelo="other/model"), make_row(1, repeticion=2)]
    write_results(path, stored)
    in_memory = [
        make_row(1, modelo="other/model", correccion=Grade.INCORRECT),
        make_row(1, repeticion=2, correccion=Grade.PARTIAL),
    ]

    save_columns(path, in_memory, HUMAN_COLUMNS)

    saved = {(row.modelo, row.repeticion): row.correccion for row in read_results(path)}
    assert saved == {
        ("vendor/model", 1): None,
        ("other/model", 1): Grade.INCORRECT,
        ("vendor/model", 2): Grade.PARTIAL,
    }


def test_the_file_decides_which_rows_exist(tmp_path: Path) -> None:
    path = tmp_path / "resultados.csv"
    write_results(path, [make_row(1), make_row(3)])

    save_columns(path, [make_row(1, correccion=Grade.CORRECT), make_row(2)], HUMAN_COLUMNS)

    assert [(row.id, row.correccion) for row in read_results(path)] == [
        (1, Grade.CORRECT),
        (3, None),
    ]


def test_text_with_commas_quotes_and_accents_survives_the_save(tmp_path: Path) -> None:
    path = tmp_path / "resultados.csv"
    answer = 'Sí, «canción» dijo "algo",\nen dos líneas'
    write_results(path, [make_row(respuesta=answer)])
    before = path.read_bytes()

    save_columns(path, [make_row(respuesta=answer)], HUMAN_COLUMNS)

    assert path.read_bytes() == before


def test_a_saver_writes_every_few_rows_and_the_rest_when_flushed(tmp_path: Path) -> None:
    path = tmp_path / "resultados.csv"
    write_results(path, [make_row(1), make_row(2), make_row(3)])
    saver = ColumnSaver(path, JUDGE_COLUMNS, every=2)

    saver.add(make_row(1, correccion_juez=Grade.CORRECT))
    assert [row.correccion_juez for row in read_results(path)] == [None, None, None]
    saver.add(make_row(2, correccion_juez=Grade.PARTIAL))
    assert [row.correccion_juez for row in read_results(path)] == [
        Grade.CORRECT,
        Grade.PARTIAL,
        None,
    ]
    saver.add(make_row(3, correccion_juez=Grade.INCORRECT))
    saver.flush()

    assert read_results(path)[2].correccion_juez is Grade.INCORRECT


def test_saving_leaves_no_temporary_file_behind(tmp_path: Path) -> None:
    path = tmp_path / "resultados.csv"
    write_results(path, [make_row(1)])

    save_columns(path, [make_row(1, correccion=Grade.CORRECT)], HUMAN_COLUMNS)

    assert sorted(item.name for item in tmp_path.iterdir()) == [
        "resultados.csv",
        "resultados.csv.lock",
    ]
