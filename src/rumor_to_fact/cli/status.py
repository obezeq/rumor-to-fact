"""The ``rtf status`` command: the progress checklist in the terminal."""

import typer

from rumor_to_fact.cli._project import CasesOption, ConfigOption, ResultsOption, load_project
from rumor_to_fact.reporting.progress import progress, render_checklist


def register(app: typer.Typer) -> None:
    """Attach the ``status`` command to the app."""
    app.command()(status)


def status(
    cases: CasesOption = None, results: ResultsOption = None, config: ConfigOption = None
) -> None:
    """Show how far the evaluation is: cases, responses, author grades and judge grades."""
    project = load_project(cases, results, config)
    typer.echo(render_checklist(progress(project.cases, project.rows, project.config)))
