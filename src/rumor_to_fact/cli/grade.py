"""The ``rtf grade`` command: the author grades the answers by hand, blind to the model."""

from pathlib import Path
from typing import Annotated

import typer

from rumor_to_fact.grading.session import grade_interactively
from rumor_to_fact.grading.store import HUMAN_COLUMNS, save_columns
from rumor_to_fact.settings import repo_root
from rumor_to_fact.storage.cases import read_cases
from rumor_to_fact.storage.results import read_results
from rumor_to_fact.storage.table import TableFileError


def register(app: typer.Typer) -> None:
    """Attach the ``grade`` command to ``app``."""
    app.command("grade")(grade_answers)


def grade_answers(
    results: Annotated[
        Path | None,
        typer.Option(help="Results file to grade. Default: resultados.csv at the repo root."),
    ] = None,
    cases: Annotated[
        Path | None,
        typer.Option(help="Cases file with the criteria. Default: casos.csv at the repo root."),
    ] = None,
    all_answers: Annotated[
        bool,
        typer.Option("--all", help="Offer every answer again, not only those without a grade."),
    ] = False,
    seed: Annotated[
        int, typer.Option(help="Seed of the shuffled order in which answers are offered.")
    ] = 0,
) -> None:
    """Grade the answers by hand without seeing the model or the judge's grade.

    Each grade is saved as soon as it is typed, so the session can be stopped
    with q and resumed later. Only the author's columns are written.
    """
    results_path = results if results is not None else repo_root() / "resultados.csv"
    cases_path = cases if cases is not None else repo_root() / "casos.csv"
    try:
        case_list, rows = read_cases(cases_path), read_results(results_path)
    except (TableFileError, OSError) as error:
        typer.echo(f"error: {error}", err=True)
        raise typer.Exit(code=1) from error
    if not rows:
        typer.echo("No results yet: there is nothing to grade. Run the evaluation first.")
        return
    grade_interactively(
        rows,
        case_list,
        input_fn=input,
        output_fn=typer.echo,
        only_missing=not all_answers,
        shuffle_seed=seed,
        on_save=lambda graded: save_columns(results_path, graded, HUMAN_COLUMNS),
    )
