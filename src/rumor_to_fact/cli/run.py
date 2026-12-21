"""The ``rtf run`` command: send the cases to the models and update the results file.

It is the same use case as the ``evaluar.py`` deliverable, with a progress bar and an
optional small thread pool.
"""

from pathlib import Path
from typing import Annotated

import typer
from rich.progress import BarColumn, MofNCompleteColumn, Progress, TextColumn, TimeElapsedColumn

from rumor_to_fact.domain import Case, ResultRow
from rumor_to_fact.evaluation.manifest import write_manifest
from rumor_to_fact.evaluation.merging import backup_results, merge_run
from rumor_to_fact.evaluation.paths import resolve_paths
from rumor_to_fact.evaluation.runner import MAX_WORKERS, new_run_id, run_evaluation
from rumor_to_fact.evaluation.summary import describe_run
from rumor_to_fact.evaluation.wiring import ModelSelectionError, build_client, select_models
from rumor_to_fact.llm.base import ChatClient, LLMError
from rumor_to_fact.settings import (
    ConfigError,
    EvaluationConfig,
    load_config,
    load_settings,
    repo_root,
)
from rumor_to_fact.storage.cases import read_cases
from rumor_to_fact.storage.raw_log import RawLog
from rumor_to_fact.storage.results import read_results, write_results
from rumor_to_fact.storage.table import TableFileError


def register(app: typer.Typer) -> None:
    """Attach the ``run`` command to ``app``."""
    app.command(name="run")(run)


def run(
    cases: Annotated[
        Path | None, typer.Option(help="Test cases CSV. Default: casos.csv at the repo root.")
    ] = None,
    out: Annotated[
        Path | None,
        typer.Option(
            help="Results CSV to update. Default: resultados.csv at the repo root "
            "(.cache/dry-run/resultados.csv in a dry run)."
        ),
    ] = None,
    config: Annotated[
        Path, typer.Option(help="Evaluation config with the models and the shared parameters.")
    ] = Path("config/evaluation.toml"),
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
) -> None:
    """Send every case to every configured model and update the results file.

    Every model receives the same system prompt and the same parameters. Grades already
    typed into the results file are kept for every answer that did not change.
    """
    cases_file = cases if cases is not None else repo_root() / "casos.csv"
    paths = resolve_paths(out, data_dir, dry_run=dry_run)
    try:
        settings = load_settings()
        selected = select_models(load_config(config), models)
        system_prompt = selected.system_prompt_file.read_text(encoding="utf-8").strip()
        loaded = read_cases(cases_file)
        if not loaded:
            typer.echo(f"{cases_file} holds no test cases yet (only the header): nothing to run.")
            return
        # Read once now so a damaged results file stops the run before any API call.
        read_results(paths.results)
        client = build_client(settings, dry_run=dry_run, use_cache=not no_cache)

        run_id = new_run_id()
        raw_log = RawLog(paths.raw_log(run_id))
        fresh = _run_with_progress(
            loaded, selected, client, system_prompt, run_id, raw_log, workers
        )

        # Read again: grades saved while the models were answering must not be lost.
        outcome = merge_run(read_results(paths.results), fresh)
        if outcome.cleared_grades:
            backup_results(paths.results, paths.backup(run_id))
        write_results(paths.results, outcome.rows)
        write_manifest(
            paths.manifest(run_id),
            run_id=run_id,
            config=selected,
            system_prompt=system_prompt,
            cases_file=cases_file,
            raw_log=raw_log.path,
            rows=fresh,
            dry_run=dry_run,
        )
    except (ConfigError, TableFileError, ModelSelectionError, LLMError, OSError) as error:
        typer.echo(f"error: {error}", err=True)
        raise typer.Exit(code=1) from error
    for line in describe_run(run_id, fresh, outcome, paths):
        typer.echo(line)


def _run_with_progress(
    cases: list[Case],
    config: EvaluationConfig,
    client: ChatClient,
    system_prompt: str,
    run_id: str,
    raw_log: RawLog,
    workers: int,
) -> list[ResultRow]:
    """Run the evaluation behind a progress bar."""
    columns = (
        TextColumn("{task.description}"),
        BarColumn(),
        MofNCompleteColumn(),
        TimeElapsedColumn(),
    )
    with Progress(*columns) as progress:
        task = progress.add_task("Calling the models", total=None)
        return run_evaluation(
            cases,
            config,
            client,
            system_prompt=system_prompt,
            run_id=run_id,
            raw_log=raw_log,
            on_progress=lambda done, total: progress.update(task, completed=done, total=total),
            max_workers=workers,
        )
