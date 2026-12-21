"""Shared by the reporting commands: default file locations, loading and clean failures."""

from dataclasses import dataclass
from pathlib import Path
from typing import Annotated, NoReturn

import typer

from rumor_to_fact import settings
from rumor_to_fact.domain import Case, ResultRow
from rumor_to_fact.settings import ConfigError, EvaluationConfig, load_config
from rumor_to_fact.storage.cases import read_cases
from rumor_to_fact.storage.results import read_results
from rumor_to_fact.storage.table import TableFileError

CASES_FILE = "casos.csv"
RESULTS_FILE = "resultados.csv"

CasesOption = Annotated[
    Path | None,
    typer.Option("--cases", help="The cases file. Default: casos.csv at the repository root."),
]
ResultsOption = Annotated[
    Path | None,
    typer.Option(
        "--results", help="The results file. Default: resultados.csv at the repository root."
    ),
]
ConfigOption = Annotated[
    Path | None,
    typer.Option("--config", help="The evaluation config. Default: config/evaluation.toml."),
]


@dataclass(frozen=True)
class Project:
    """The data every reporting command works on."""

    cases: list[Case]
    rows: list[ResultRow]
    config: EvaluationConfig


def at_root(name: str) -> Path:
    """Return the path of a file or directory of the repository."""
    return settings.repo_root() / name


def fail(message: str) -> NoReturn:
    """Print an error to stderr and exit with status 1."""
    typer.echo(f"error: {message}", err=True)
    raise typer.Exit(1)


def load_cases(path: Path | None) -> list[Case]:
    """Read the cases, exiting with a clear message when the file is unreadable."""
    try:
        return read_cases(path or at_root(CASES_FILE))
    except TableFileError as error:
        fail(str(error))


def load_results(path: Path | None) -> list[ResultRow]:
    """Read the results, exiting with a clear message when the file is unreadable."""
    try:
        return read_results(path or at_root(RESULTS_FILE))
    except TableFileError as error:
        fail(str(error))


def load_project(cases: Path | None, results: Path | None, config: Path | None) -> Project:
    """Read the cases, the results and the config, exiting cleanly on an unreadable file."""
    try:
        loaded_config = load_config(config.resolve()) if config else load_config()
    except ConfigError as error:
        fail(str(error))
    return Project(cases=load_cases(cases), rows=load_results(results), config=loaded_config)
