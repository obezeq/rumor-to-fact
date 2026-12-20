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
    """Attach the commands of every ``rumor_to_fact.cli.<name>`` module that exists.

    Each module exposes ``register(app)``. A module that has not been written yet is
    skipped, so the app works while the project is built piece by piece. Any other
    import failure, such as a missing dependency inside an existing module, is raised.
    """
    for name in names:
        module_name = f"{__package__}.{name}"
        try:
            module = importlib.import_module(module_name)
        except ModuleNotFoundError as error:
            if error.name != module_name:
                raise
            continue
        module.register(target)


register_commands(app)
