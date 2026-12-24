"""The ``rtf report`` and ``rtf evidence`` commands: generated documentation."""

from pathlib import Path
from typing import Annotated

import typer

from rumor_to_fact.cli._project import (
    CasesOption,
    ConfigOption,
    ResultsOption,
    at_root,
    fail,
    load_project,
)
from rumor_to_fact.reporting.evidence import EvidenceError, write_evidence
from rumor_to_fact.reporting.readme import (
    CaseGroupError,
    MarkerError,
    build_readme_blocks,
    has_markers,
    render_blocks,
)

README_FILE = "README.md"
RUNS_DIR = "data/runs"
RAW_DIR = "data/raw"
EVIDENCE_DIR = "docs/evidence"


def register(app: typer.Typer) -> None:
    """Attach the ``report`` and ``evidence`` commands to the app."""
    app.command()(report)
    app.command()(evidence)


def report(
    check: Annotated[
        bool,
        typer.Option("--check", help="Write nothing; exit 1 when the README is out of date."),
    ] = False,
    readme: Annotated[
        Path | None,
        typer.Option("--readme", help="The document to update. Default: README.md at the root."),
    ] = None,
    cases: CasesOption = None,
    results: ResultsOption = None,
    config: ConfigOption = None,
) -> None:
    """Rewrite the generated README blocks (the text between AUTO markers) in place."""
    project = load_project(cases, results, config)
    path = readme or at_root(README_FILE)
    try:
        document = path.read_bytes().decode("utf-8")
    except (OSError, UnicodeDecodeError) as error:
        fail(f"cannot read {path}: {error}")
    if not has_markers(document):
        typer.echo(f"{path} has no AUTO markers yet: nothing to update.")
        return
    try:
        blocks = build_readme_blocks(project.cases, project.rows, project.config)
        updated = render_blocks(blocks, document)
    except CaseGroupError as error:
        fail(str(error))
    except MarkerError as error:
        fail(f"{path}: {error}")
    if updated == document:
        typer.echo(f"{path} is up to date.")
        return
    if check:
        fail(f"{path} is out of date: run `rtf report` and commit the result.")
    path.write_bytes(updated.encode("utf-8"))
    typer.echo(f"Updated the generated blocks of {path}.")


def evidence(
    runs_dir: Annotated[
        Path | None, typer.Option("--runs-dir", help="Run manifests. Default: data/runs.")
    ] = None,
    raw_dir: Annotated[
        Path | None, typer.Option("--raw-dir", help="Raw API logs. Default: data/raw.")
    ] = None,
    out_dir: Annotated[
        Path | None, typer.Option("--out-dir", help="Where to write. Default: docs/evidence.")
    ] = None,
) -> None:
    """Write a summary page per evaluation run (date, models, calls, tokens, cost, errors)."""
    target = out_dir or at_root(EVIDENCE_DIR)
    try:
        written = write_evidence(runs_dir or at_root(RUNS_DIR), raw_dir or at_root(RAW_DIR), target)
    except EvidenceError as error:
        fail(str(error))
    if not written:
        typer.echo("No runs yet: there is nothing to summarise.")
        return
    typer.echo(f"Wrote {len(written)} files to {target}.")
