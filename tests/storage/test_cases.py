from pathlib import Path

import pytest

from rumor_to_fact.domain import Case
from rumor_to_fact.storage.cases import CasesFileError, read_cases

HEADER = "id,entrada,respuesta_esperada,criterio,fenomeno\n"


def write(tmp_path: Path, text: str, *, encoding: str = "utf-8") -> Path:
    path = tmp_path / "casos.csv"
    path.write_bytes(text.encode(encoding))
    return path


def test_a_header_only_file_has_no_cases(tmp_path: Path) -> None:
    assert read_cases(write(tmp_path, HEADER)) == []


def test_reads_cases_in_file_order(tmp_path: Path) -> None:
    path = write(tmp_path, HEADER + "2,dos,r2,c2,demo\n1,uno,r1,c1,demo\n")

    assert read_cases(path) == [
        Case(id=2, entrada="dos", respuesta_esperada="r2", criterio="c2", fenomeno="demo"),
        Case(id=1, entrada="uno", respuesta_esperada="r1", criterio="c1", fenomeno="demo"),
    ]


def test_keeps_commas_quotes_newlines_and_spanish_characters_verbatim(tmp_path: Path) -> None:
    entrada = 'Resume: «El alcalde, según "fuentes", habría dimitido.»\nSegunda línea, ¿sí?'
    quoted = entrada.replace('"', '""')
    path = write(tmp_path, HEADER + f'1,"{quoted}",  esperada ,criterio,demo\n')

    (case,) = read_cases(path)

    assert case.entrada == entrada
    assert case.respuesta_esperada == "  esperada "


def test_keeps_carriage_returns_inside_a_field(tmp_path: Path) -> None:
    path = write(tmp_path, HEADER + '1,"uno\r\ndos",r,c,demo\r\n')

    (case,) = read_cases(path)

    assert case.entrada == "uno\r\ndos"


def test_tolerates_the_byte_order_mark_that_spreadsheets_add(tmp_path: Path) -> None:
    path = write(tmp_path, HEADER + "1,e,r,c,demo\n", encoding="utf-8-sig")

    assert [case.id for case in read_cases(path)] == [1]


def test_rejects_a_missing_file(tmp_path: Path) -> None:
    with pytest.raises(CasesFileError, match="not found"):
        read_cases(tmp_path / "missing.csv")


def test_rejects_an_empty_file(tmp_path: Path) -> None:
    with pytest.raises(CasesFileError, match="header"):
        read_cases(write(tmp_path, ""))


@pytest.mark.parametrize(
    "header",
    [
        "id,entrada,respuesta_esperada,criterio\n",
        "id,entrada,respuesta_esperada,criterio,fenomeno,extra\n",
        "entrada,id,respuesta_esperada,criterio,fenomeno\n",
        "id;entrada;respuesta_esperada;criterio;fenomeno\n",
        "ID,entrada,respuesta_esperada,criterio,fenomeno\n",
    ],
)
def test_rejects_any_header_other_than_the_required_columns(tmp_path: Path, header: str) -> None:
    with pytest.raises(CasesFileError, match="header"):
        read_cases(write(tmp_path, header))


def test_reports_the_line_of_a_row_with_too_few_fields(tmp_path: Path) -> None:
    path = write(tmp_path, HEADER + "1,e,r,c,demo\n2,e,r,c\n")

    with pytest.raises(CasesFileError, match="line 3"):
        read_cases(path)


def test_reports_the_line_of_a_row_with_too_many_fields(tmp_path: Path) -> None:
    path = write(tmp_path, HEADER + "1,e,r,c,demo,extra\n")

    with pytest.raises(CasesFileError, match="line 2"):
        read_cases(path)


def test_reports_the_line_of_a_non_numeric_id(tmp_path: Path) -> None:
    path = write(tmp_path, HEADER + '1,"dos\nlíneas",r,c,demo\nabc,e,r,c,demo\n')

    with pytest.raises(CasesFileError, match="line 4"):
        read_cases(path)


def test_skips_blank_lines(tmp_path: Path) -> None:
    path = write(tmp_path, HEADER + "\n1,e,r,c,demo\n\n2,e,r,c,demo\n\n")

    assert [case.id for case in read_cases(path)] == [1, 2]


def test_reports_csv_that_the_parser_cannot_read(tmp_path: Path) -> None:
    oversized = "x" * 200_000
    path = write(tmp_path, HEADER + f"1,{oversized},r,c,demo\n")

    with pytest.raises(CasesFileError, match="malformed CSV"):
        read_cases(path)


def test_rejects_a_file_that_is_not_utf8(tmp_path: Path) -> None:
    path = write(tmp_path, HEADER + "1,canción,r,c,demo\n", encoding="latin-1")

    with pytest.raises(CasesFileError, match="UTF-8"):
        read_cases(path)
