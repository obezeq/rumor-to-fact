"""The ``rtf judge`` command: grade the answers with the judge model."""

import importlib
from pathlib import Path
from typing import Annotated, NoReturn

import typer

from rumor_to_fact.domain import Case, ResultRow
from rumor_to_fact.grading.answers import is_error_answer
from rumor_to_fact.grading.store import JUDGE_COLUMNS, save_columns
from rumor_to_fact.judging.judge import FAILED_MARKER, UNPARSED_MARKER, judge_rows, rows_to_judge
from rumor_to_fact.judging.prompts import JudgePromptError, build_judge_messages
from rumor_to_fact.llm.base import ChatClient, ChatMessage, LLMError
from rumor_to_fact.settings import ConfigError, JudgeConfig, load_config, load_settings, repo_root
from rumor_to_fact.storage.cases import read_cases
from rumor_to_fact.storage.results import read_results, write_results
from rumor_to_fact.storage.table import TableFileError


def register(app: typer.Typer) -> None:
    """Attach the ``judge`` command to ``app``."""
    app.command("judge")(judge_answers)


def judge_answers(
    results: Annotated[
        Path | None,
        typer.Option(help="Results file to judge. Default: resultados.csv at the repo root."),
    ] = None,
    cases: Annotated[
        Path | None,
        typer.Option(help="Cases file with the criteria. Default: casos.csv at the repo root."),
    ] = None,
    config: Annotated[
        Path, typer.Option(help="Evaluation config that names the judge model.")
    ] = Path("config/evaluation.toml"),
    prompt_version: Annotated[
        str | None,
        typer.Option(help="Judge prompt variant, such as v1 or v2. Default: the config's."),
    ] = None,
    all_answers: Annotated[
        bool,
        typer.Option(
            "--all", help="Judge every answer again, not only those without a judge grade."
        ),
    ] = False,
    out: Annotated[
        Path | None,
        typer.Option(
            help="Write to this file instead of --results, to keep one prompt variant apart "
            "for the A/B comparison. Every answer is judged for it."
        ),
    ] = None,
    dry_run: Annotated[
        bool,
        typer.Option("--dry-run", help="Show what would be sent; call no API and write no file."),
    ] = False,
) -> None:
    """Grade the answers with the judge model, which never sees the model behind them.

    Only the judge columns are written; the author's grades are never touched.
    """
    results_path = results if results is not None else repo_root() / "resultados.csv"
    cases_path = cases if cases is not None else repo_root() / "casos.csv"
    separate_file = out is not None and out.resolve() != results_path.resolve()
    judge = _judge_config(config, prompt_version)
    case_list, rows = _read_inputs(cases_path, results_path)
    if not rows:
        typer.echo("No results yet: there is nothing to judge. Run the evaluation first.")
        return

    only_missing = not (all_answers or separate_file)
    pending = rows_to_judge(rows, case_list, only_missing=only_missing)
    typer.echo(f"Judge: {judge.model} (prompt {judge.prompt_version})")
    typer.echo(f"Answers to judge: {len(pending)} of {len(rows)}")
    _report_skipped(rows, case_list)
    if not pending:
        typer.echo("Nothing to judge: every answer that can be judged has a judge grade.")
        return
    first_request = _first_request(pending[0], case_list, judge)
    if dry_run:
        typer.echo("Dry run: nothing was sent and nothing was written. First request:")
        for message in first_request:
            typer.echo(f"\n--- {message.role} ---\n{message.content}")
        return

    try:
        client = build_client()
    except LLMError as error:
        _fail(str(error))
    with typer.progressbar(length=len(pending), label="Judging") as bar:
        judged = judge_rows(
            rows,
            case_list,
            client,
            judge,
            only_missing=only_missing,
            on_progress=lambda done, total: bar.update(1),
        )
    if out is not None and separate_file:
        write_results(out, judged)
    else:
        save_columns(results_path, judged, JUDGE_COLUMNS)
    typer.echo(f"Saved to {out if separate_file else results_path}")
    _report_outcome(pending, judged)


def build_client() -> ChatClient:
    """Return the OpenRouter client behind the disk cache.

    The adapters are imported here, when a judge run needs them, so ``--help`` and
    ``--dry-run`` work without the HTTP stack and without an API key.

    Raises:
        LLMError: If no API key is configured.
    """
    openrouter = importlib.import_module("rumor_to_fact.llm.openrouter")
    cache = importlib.import_module("rumor_to_fact.llm.cache")
    client: ChatClient = cache.CachedChatClient(openrouter.OpenRouterClient(load_settings()))
    return client


def _judge_config(config_path: Path, prompt_version: str | None) -> JudgeConfig:
    try:
        judge = load_config(config_path).judge
    except ConfigError as error:
        _fail(str(error))
    if prompt_version is None:
        return judge
    return judge.model_copy(update={"prompt_version": prompt_version})


def _read_inputs(cases_path: Path, results_path: Path) -> tuple[list[Case], list[ResultRow]]:
    try:
        return read_cases(cases_path), read_results(results_path)
    except (TableFileError, OSError) as error:
        _fail(str(error))


def _first_request(
    row: ResultRow, cases: list[Case], judge: JudgeConfig
) -> tuple[ChatMessage, ...]:
    """Build the messages for ``row``, which also checks that the prompt variant exists."""
    case = next(case for case in cases if case.id == row.id)
    try:
        return build_judge_messages(case, row.respuesta, judge.prompt_version)
    except JudgePromptError as error:
        _fail(str(error))


def _report_skipped(rows: list[ResultRow], cases: list[Case]) -> None:
    known = {case.id for case in cases}
    errors = sum(is_error_answer(row.respuesta) for row in rows)
    orphans = sum(row.id not in known for row in rows)
    if errors:
        typer.echo(f"Error answers skipped: {errors}")
    if orphans:
        typer.echo(f"Answers without a case skipped: {orphans}")


def _report_outcome(pending: list[ResultRow], judged: list[ResultRow]) -> None:
    """Summarise the run; exit with an error code when a call to the judge failed."""
    sent = {(row.id, row.modelo, row.repeticion) for row in pending}
    outcome = [row for row in judged if (row.id, row.modelo, row.repeticion) in sent]
    graded = sum(row.correccion_juez is not None for row in outcome)
    unparsed = sum(row.justificacion_juez.startswith(UNPARSED_MARKER) for row in outcome)
    failed = len(outcome) - graded - unparsed
    typer.echo(
        f"Answers judged: {len(outcome)} (graded {graded}, unparsed {unparsed}, failed {failed})"
    )
    if unparsed:
        typer.echo(
            f"Unparsed replies are kept in justificacion_juez after {UNPARSED_MARKER} "
            "and have no grade."
        )
    if failed:
        _fail(f"{failed} judge calls failed (see {FAILED_MARKER} notes); run the command again.")


def _fail(message: str) -> NoReturn:
    typer.echo(f"error: {message}", err=True)
    raise typer.Exit(code=1)
