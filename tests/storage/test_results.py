from pathlib import Path

import pytest

from rumor_to_fact.domain import Grade, ResultRow
from rumor_to_fact.storage.results import (
    ResultsFileError,
    merge_results,
    read_results,
    write_results,
)

HEADER = (
    "id,modelo,tipo_modelo,repeticion,respuesta,correccion,justificacion,"
    "correccion_juez,justificacion_juez,ejecucion\n"
)


def make_row(
    case_id: int = 1,
    modelo: str = "vendor/model",
    repeticion: int = 1,
    respuesta: str = "respuesta",
    **fields: object,
) -> ResultRow:
    return ResultRow.model_validate(
        {
            "id": case_id,
            "modelo": modelo,
            "tipo_modelo": "small",
            "repeticion": repeticion,
            "respuesta": respuesta,
            **fields,
        }
    )


def graded_row(**fields: object) -> ResultRow:
    return make_row(
        correccion=Grade.PARTIAL,
        justificacion="falta la palabra",
        correccion_juez=Grade.INCORRECT,
        justificacion_juez="no contiene azul",
        ejecucion="run-1",
        **fields,  # type: ignore[arg-type]
    )


def test_writing_no_rows_leaves_only_the_header(tmp_path: Path) -> None:
    path = tmp_path / "resultados.csv"

    write_results(path, [])

    assert path.read_bytes() == HEADER.encode("utf-8")
    assert read_results(path) == []


def test_writes_plain_utf8_without_bom_and_with_minimal_quoting(tmp_path: Path) -> None:
    path = tmp_path / "resultados.csv"

    write_results(path, [graded_row(respuesta="Sí, «canción» añeja")])

    expected = (
        HEADER + '1,vendor/model,small,1,"Sí, «canción» añeja",parcialmente correcta,'
        "falta la palabra,incorrecta,no contiene azul,run-1\n"
    )
    assert path.read_bytes() == expected.encode("utf-8")


def test_tricky_text_round_trips_unchanged(tmp_path: Path) -> None:
    tricky = [
        'comas, "comillas" y «angulares»',
        "varias\nlíneas\n\ncon hueco",
        "retorno\r\nde carro y \r suelto",
        "  espacios alrededor  ",
        "áéíóúüñ ¿¡ — … € 你好 🙂",
        "",
        '"',
        ",",
    ]
    rows = [
        make_row(case_id=index, respuesta=text, justificacion=text, justificacion_juez=text)
        for index, text in enumerate(tricky, start=1)
    ]
    first = tmp_path / "first.csv"
    second = tmp_path / "second.csv"

    write_results(first, rows)
    read_back = read_results(first)
    write_results(second, read_back)

    assert read_back == rows
    assert second.read_bytes() == first.read_bytes()


def test_rows_are_written_in_a_stable_order(tmp_path: Path) -> None:
    path = tmp_path / "resultados.csv"
    rows = [
        make_row(case_id=2, modelo="a/model"),
        make_row(case_id=1, modelo="b/model", repeticion=2),
        make_row(case_id=10, modelo="a/model"),
        make_row(case_id=1, modelo="b/model", repeticion=1),
        make_row(case_id=1, modelo="a/model"),
    ]

    write_results(path, rows)

    assert [(row.id, row.modelo, row.repeticion) for row in read_results(path)] == [
        (1, "a/model", 1),
        (1, "b/model", 1),
        (1, "b/model", 2),
        (2, "a/model", 1),
        (10, "a/model", 1),
    ]


def test_writing_replaces_the_file_without_leaving_temporary_files(tmp_path: Path) -> None:
    path = tmp_path / "resultados.csv"
    write_results(path, [make_row(respuesta="vieja")])

    write_results(path, [make_row(respuesta="nueva")])

    assert [row.respuesta for row in read_results(path)] == ["nueva"]
    assert [entry.name for entry in tmp_path.iterdir()] == ["resultados.csv"]


def test_a_missing_results_file_means_no_results_yet(tmp_path: Path) -> None:
    assert read_results(tmp_path / "missing.csv") == []


def test_reads_grades_typed_by_hand_with_stray_spaces_or_capitals(tmp_path: Path) -> None:
    path = tmp_path / "resultados.csv"
    path.write_text(
        HEADER + "1,vendor/model,small,1,texto, Correcta ,,PARCIALMENTE CORRECTA,,run-1\n",
        encoding="utf-8",
    )

    (row,) = read_results(path)

    assert row.correccion is Grade.CORRECT
    assert row.correccion_juez is Grade.PARTIAL


def test_tolerates_the_byte_order_mark_that_spreadsheets_add(tmp_path: Path) -> None:
    path = tmp_path / "resultados.csv"
    path.write_text(HEADER + "1,vendor/model,small,1,texto,,,,,\n", encoding="utf-8-sig")

    assert [row.respuesta for row in read_results(path)] == ["texto"]


def test_rejects_an_unknown_grade_instead_of_guessing(tmp_path: Path) -> None:
    path = tmp_path / "resultados.csv"
    path.write_text(HEADER + "1,vendor/model,small,1,texto,correct,,,,\n", encoding="utf-8")

    with pytest.raises(ResultsFileError, match=r"line 2.*correccion.*'correct'"):
        read_results(path)


def test_rejects_a_header_other_than_the_result_columns(tmp_path: Path) -> None:
    path = tmp_path / "resultados.csv"
    path.write_text("id,modelo,respuesta\n", encoding="utf-8")

    with pytest.raises(ResultsFileError, match="header"):
        read_results(path)


def test_rejects_an_empty_file(tmp_path: Path) -> None:
    path = tmp_path / "resultados.csv"
    path.write_text("", encoding="utf-8")

    with pytest.raises(ResultsFileError, match="header"):
        read_results(path)


def test_reports_the_line_of_a_row_with_an_invalid_value(tmp_path: Path) -> None:
    path = tmp_path / "resultados.csv"
    path.write_text(HEADER + "1,vendor/model,small,first,texto,,,,,\n", encoding="utf-8")

    with pytest.raises(ResultsFileError, match=r"line 2: repeticion"):
        read_results(path)


def test_rejects_two_rows_for_the_same_case_model_and_repetition(tmp_path: Path) -> None:
    path = tmp_path / "resultados.csv"
    row = "1,vendor/model,small,1,texto,,,,,\n"
    path.write_text(HEADER + row + row, encoding="utf-8")

    with pytest.raises(ResultsFileError, match="line 3"):
        read_results(path)


def test_reports_the_line_of_a_malformed_row(tmp_path: Path) -> None:
    path = tmp_path / "resultados.csv"
    path.write_text(HEADER + "1,vendor/model,small\n", encoding="utf-8")

    with pytest.raises(ResultsFileError, match="line 2"):
        read_results(path)


def test_merge_keeps_grades_when_the_answer_is_unchanged() -> None:
    existing = [graded_row()]
    fresh = [make_row(ejecucion="run-2")]

    (merged,) = merge_results(existing, fresh)

    assert merged.correccion is Grade.PARTIAL
    assert merged.justificacion == "falta la palabra"
    assert merged.correccion_juez is Grade.INCORRECT
    assert merged.justificacion_juez == "no contiene azul"
    assert merged.ejecucion == "run-2"


def test_merge_clears_grades_when_the_answer_changed() -> None:
    existing = [graded_row()]
    fresh = [make_row(respuesta="otra respuesta", ejecucion="run-2")]

    (merged,) = merge_results(existing, fresh)

    assert merged == make_row(respuesta="otra respuesta", ejecucion="run-2")


def test_merge_never_carries_grades_onto_a_changed_answer() -> None:
    existing = [graded_row()]
    fresh = [graded_row(respuesta="otra respuesta")]

    (merged,) = merge_results(existing, fresh)

    assert merged.correccion is None
    assert merged.correccion_juez is None
    assert (merged.justificacion, merged.justificacion_juez) == ("", "")


def test_merge_keeps_existing_rows_that_were_not_run_again() -> None:
    kept = graded_row(case_id=1)
    existing = [kept, graded_row(case_id=2)]
    fresh = [make_row(case_id=2), make_row(case_id=3)]

    merged = merge_results(existing, fresh)

    assert [row.id for row in merged] == [1, 2, 3]
    assert merged[0] == kept
    assert merged[1].correccion is Grade.PARTIAL
    assert merged[2].correccion is None


def test_merge_tells_rows_apart_by_case_model_and_repetition() -> None:
    existing = [graded_row(case_id=1, modelo="a/model", repeticion=1)]
    fresh = [
        make_row(case_id=1, modelo="a/model", repeticion=2),
        make_row(case_id=1, modelo="b/model", repeticion=1),
    ]

    merged = merge_results(existing, fresh)

    assert [(row.modelo, row.repeticion, row.correccion) for row in merged] == [
        ("a/model", 1, Grade.PARTIAL),
        ("a/model", 2, None),
        ("b/model", 1, None),
    ]


def test_merge_does_not_modify_its_inputs() -> None:
    existing = [graded_row()]
    fresh = [make_row(respuesta="otra respuesta")]
    before = [row.model_copy() for row in existing + fresh]

    merge_results(existing, fresh)

    assert existing + fresh == before
