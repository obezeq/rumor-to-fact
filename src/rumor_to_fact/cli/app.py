"""The ``rtf`` Typer application and the registration of its command modules."""

import importlib
from collections.abc import Iterable
from importlib.metadata import version as package_version

import typer

COMMAND_MODULES = ("run", "judge", "grade", "report", "validate", "ab", "status")

app = typer.Typer(no_args_is_help=True, add_completion=False)


@app.callback()
def main() -> None:
    """Evaluate language models on the Spanish reportative conditional."""


@app.command()
def version() -> None:
    """Print the installed version."""
    typer.echo(f"rumor-to-fact {package_version('rumor-to-fact')}")


def register_commands(target: typer.Typer, names: Iterable[str] = COMMAND_MODULES) -> None:
    """Attach the commands of every ``rumor_to_fact.cli.<name>`` module in ``names``.

    Each module exposes ``register(app)``. A name without a module is an error, so a
    command that is deleted or misspelt cannot go missing unnoticed.
    """
    for name in names:
        importlib.import_module(f"{__package__}.{name}").register(target)


register_commands(app)
