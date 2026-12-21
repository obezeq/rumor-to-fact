import pytest

from rumor_to_fact.reporting.tables import decimal, escape_cell, markdown_table, percent


def test_a_table_has_a_header_a_separator_and_one_line_per_row() -> None:
    table = markdown_table(["Model", "Accuracy"], [["A", "50.0%"], ["B", "75.0%"]])

    assert table == ("| Model | Accuracy |\n| --- | --- |\n| A | 50.0% |\n| B | 75.0% |")


def test_a_table_without_rows_keeps_its_header() -> None:
    assert markdown_table(["Model"], []) == "| Model |\n| --- |"


def test_cells_that_are_not_text_are_converted() -> None:
    assert markdown_table(["n"], [[3]]) == "| n |\n| --- |\n| 3 |"


def test_a_row_with_the_wrong_number_of_cells_is_rejected() -> None:
    with pytest.raises(ValueError, match="2 cells"):
        markdown_table(["a", "b"], [["only one"]])


def test_pipes_and_line_breaks_cannot_break_a_cell() -> None:
    assert escape_cell("a|b") == "a\\|b"
    assert escape_cell("first\nsecond\r\nthird") == "first<br>second<br>third"


def test_cells_are_escaped_inside_a_table() -> None:
    assert markdown_table(["x"], [["a|b"]]).endswith("| a\\|b |")


@pytest.mark.parametrize(
    ("value", "text"),
    [(0.0, "0.0%"), (0.5, "50.0%"), (2 / 3, "66.7%"), (1.0, "100.0%"), (None, "n/a")],
)
def test_percent_shows_one_decimal_or_not_available(value: float | None, text: str) -> None:
    assert percent(value) == text


@pytest.mark.parametrize(
    ("value", "text"),
    [(0.0, "0.00"), (0.5238, "0.52"), (-1.0, "-1.00"), (1.0, "1.00"), (None, "n/a")],
)
def test_decimal_shows_two_decimals_or_not_available(value: float | None, text: str) -> None:
    assert decimal(value) == text
