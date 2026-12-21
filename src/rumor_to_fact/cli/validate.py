"""The ``rtf validate`` command: check the test cases against the assignment's rules."""

import typer

from rumor_to_fact.cli._project import CasesOption, load_cases
from rumor_to_fact.validation import Severity, validate_cases


def register(app: typer.Typer) -> None:
    """Attach the ``validate`` command to the app."""
    app.command()(validate)


def validate(cases: CasesOption = None) -> None:
    """Check the test cases against the assignment's rules; exit 1 when there are errors."""
    loaded = load_cases(cases)
    if not loaded:
        typer.echo("No cases yet: the cases file only has its header row.")
        return
    issues = validate_cases(loaded)
    for issue in issues:
        typer.echo(f"{issue.severity.value}: {issue.message}")
    errors = sum(issue.severity is Severity.ERROR for issue in issues)
    warnings = len(issues) - errors
    typer.echo(
        f"{len(loaded)} cases checked: {_counted(errors, 'error')}, "
        f"{_counted(warnings, 'warning')}."
    )
    if errors:
        raise typer.Exit(1)


def _counted(count: int, noun: str) -> str:
    return f"{count} {noun}" if count == 1 else f"{count} {noun}s"
