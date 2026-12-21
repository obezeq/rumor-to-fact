"""The ``rtf grade`` command: the author grades the answers by hand, blind to the model."""

from typing import Annotated

import typer

from rumor_to_fact.cli._project import (
    RESULTS_FILE,
    CasesOption,
    ResultsOption,
    at_root,
    load_cases,
    load_results,
)
from rumor_to_fact.grading.session import grade_interactively
from rumor_to_fact.grading.store import HUMAN_COLUMNS, save_columns


def register(app: typer.Typer) -> None:
    """Attach the ``grade`` command to ``app``."""
    app.command("grade")(grade_answers)


def grade_answers(
    results: ResultsOption = None,
    cases: CasesOption = None,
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
    results_path = results if results is not None else at_root(RESULTS_FILE)
    case_list, rows = load_cases(cases), load_results(results_path)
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
