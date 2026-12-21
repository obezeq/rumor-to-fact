"""Markdown table and number formatting helpers."""

from collections.abc import Iterable, Sequence

NOT_AVAILABLE = "n/a"


def markdown_table(headers: Sequence[str], rows: Iterable[Sequence[object]]) -> str:
    """Render a GitHub-flavoured markdown table, escaping every cell.

    Raises:
        ValueError: If a row does not have one cell per header.
    """
    lines = [_line(headers), _line(["---"] * len(headers))]
    for row in rows:
        if len(row) != len(headers):
            raise ValueError(f"expected {len(headers)} cells in every row, found {len(row)}")
        lines.append(_line([escape_cell(str(cell)) for cell in row]))
    return "\n".join(lines)


def escape_cell(text: str) -> str:
    """Make a text safe inside a table cell: escape pipes and replace line breaks."""
    return text.replace("|", "\\|").replace("\r\n", "<br>").replace("\n", "<br>")


def percent(value: float | None) -> str:
    """Format a share between 0 and 1 as a percentage with one decimal."""
    return NOT_AVAILABLE if value is None else f"{value * 100:.1f}%"


def decimal(value: float | None) -> str:
    """Format a statistic with two decimals."""
    return NOT_AVAILABLE if value is None else f"{value:.2f}"


def _line(cells: Sequence[str]) -> str:
    return f"| {' | '.join(cells)} |"
