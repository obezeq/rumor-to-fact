"""The ``rtf run`` command: send the cases to the models and update the results file.

It is the same use case as the ``evaluar.py`` deliverable, with a progress bar and an
optional small thread pool.
"""

from collections.abc import Callable
from pathlib import Path
from typing import Annotated

import typer
from rich.progress import BarColumn, MofNCompleteColumn, Progress, TextColumn, TimeElapsedColumn

from rumor_to_fact.cli._project import CASES_FILE, CasesOption, ConfigOption, at_root, fail
from rumor_to_fact.evaluation.execution import DryRunRefusedError, RunReport, execute_run
from rumor_to_fact.evaluation.paths import RunPaths, resolve_paths
from rumor_to_fact.evaluation.runner import MAX_WORKERS
from rumor_to_fact.evaluation.summary import describe_run
from rumor_to_fact.evaluation.wiring import ModelSelectionError, build_client, select_models
from rumor_to_fact.llm.base import ChatClient, LLMError
from rumor_to_fact.settings import ConfigError, EvaluationConfig, load_config, load_settings
from rumor_to_fact.storage.table import TableFileError


def register(app: typer.Typer) -> None:
    """Attach the ``run`` command to ``app``."""
    app.command(name="run")(run)


def run(
    cases: CasesOption = None,
    out: Annotated[
        Path | None,
        typer.Option(
            help="Results CSV to update. Default: resultados.csv at the repo root "
            "(.cache/dry-run/resultados.csv in a dry run)."
        ),
    ] = None,
    config: ConfigOption = None,
    models: Annotated[
        list[str] | None,
        typer.Option("--models", "-m", help="Run only this model id. Repeat it for several."),
    ] = None,
    data_dir: Annotated[
        Path | None,
        typer.Option(
            help="Folder for raw logs (raw/) and run manifests (runs/). Default: data at the "
            "repo root (.cache/dry-run/data in a dry run)."
        ),
    ] = None,
    workers: Annotated[
        int, typer.Option(min=1, max=MAX_WORKERS, help="API calls in flight at the same time.")
    ] = 1,
    dry_run: Annotated[
        bool,
        typer.Option("--dry-run", help="Use placeholder answers: no network and no API key."),
    ] = False,
    no_cache: Annotated[
        bool,
        typer.Option("--no-cache", help="Call the API even for requests answered before."),
    ] = False,
    replace_graded: Annotated[
        bool,
        typer.Option(
            "--replace-graded",
            help="Let new answers replace rows already graded by hand. The previous file is "
            "copied to the runs folder first.",
        ),
    ] = False,
) -> None:
    """Send every case to every configured model and update the results file.

    Every model receives the same system prompt and the same parameters. A row that has
    been graded by hand keeps its answer and its grades unless --replace-graded is given.
    """
    cases_file = cases if cases is not None else at_root(CASES_FILE)
    paths = resolve_paths(out, data_dir, dry_run=dry_run)
    try:
        settings = load_settings()
        selected = select_models(load_config(config), models)
        report = _run_with_progress(
            cases_file,
            paths,
            selected,
            lambda: build_client(settings, dry_run=dry_run, use_cache=not no_cache),
            dry_run=dry_run,
            replace_graded=replace_graded,
            workers=workers,
        )
    except KeyboardInterrupt:
        typer.echo(f"interrupted: the answers obtained so far were saved to {paths.results}")
        raise typer.Exit(code=130) from None
    except (
        ConfigError,
        TableFileError,
        ModelSelectionError,
        DryRunRefusedError,
        LLMError,
        OSError,
    ) as error:
        fail(str(error))
    if report is None:
        typer.echo(f"{cases_file} holds no test cases yet (only the header): nothing to run.")
        return
    for line in describe_run(report.run_id, report.fresh, report.outcome, paths):
        typer.echo(line)


def _run_with_progress(
    cases_file: Path,
    paths: RunPaths,
    config: EvaluationConfig,
    make_client: Callable[[], ChatClient],
    *,
    dry_run: bool,
    replace_graded: bool,
    workers: int,
) -> RunReport | None:
    """Run the evaluation behind a progress bar."""
    columns = (
        TextColumn("{task.description}"),
        BarColumn(),
        MofNCompleteColumn(),
        TimeElapsedColumn(),
    )
    with Progress(*columns) as progress:
        task = progress.add_task("Calling the models", total=None)
        return execute_run(
            cases_file,
            paths,
            config,
            make_client,
            dry_run=dry_run,
            replace_graded=replace_graded,
            on_progress=lambda done, total: progress.update(task, completed=done, total=total),
            max_workers=workers,
        )
