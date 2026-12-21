"""The ``rtf judge`` command: grade the answers with the judge model."""

from pathlib import Path
from typing import Annotated

import typer

from rumor_to_fact.cli._project import (
    DATA_DIR,
    RESULTS_FILE,
    CasesOption,
    ConfigOption,
    ResultsOption,
    at_root,
    fail,
    load_cases,
    load_evaluation_config,
    load_results,
)
from rumor_to_fact.domain import Case, ResultRow, is_error_answer, is_placeholder_answer
from rumor_to_fact.evaluation.runner import new_run_id
from rumor_to_fact.evaluation.wiring import build_client
from rumor_to_fact.grading.store import JUDGE_COLUMNS, ColumnSaver
from rumor_to_fact.judging.judge import (
    FAILED_MARKER,
    UNPARSED_MARKER,
    JudgeParseError,
    judge_rows,
    parse_verdict,
    rows_to_judge,
)
from rumor_to_fact.judging.manifest import (
    JudgeCounts,
    MixedJudgeError,
    check_same_judge,
    judge_run_name,
    write_judge_manifest,
)
from rumor_to_fact.judging.prompts import JudgePromptError, build_judge_messages
from rumor_to_fact.llm.base import ChatClient, ChatMessage, ChatResult, LLMError
from rumor_to_fact.settings import JudgeConfig, load_settings
from rumor_to_fact.storage.raw_log import RawLog
from rumor_to_fact.storage.results import write_results


def register(app: typer.Typer) -> None:
    """Attach the ``judge`` command to ``app``."""
    app.command("judge")(judge_answers)


def judge_answers(
    results: ResultsOption = None,
    cases: CasesOption = None,
    config: ConfigOption = None,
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
    data_dir: Annotated[
        Path | None,
        typer.Option(
            help="Folder for the raw log (raw/) and the manifest (runs/) of the judge run. "
            "Default: data at the repo root."
        ),
    ] = None,
    dry_run: Annotated[
        bool,
        typer.Option("--dry-run", help="Show what would be sent; call no API and write no file."),
    ] = False,
    no_cache: Annotated[
        bool,
        typer.Option("--no-cache", help="Ask the judge even for requests answered before."),
    ] = False,
) -> None:
    """Grade the answers with the judge model, which never sees the model behind them.

    Only the judge columns are written; the author's grades are never touched. Every
    exchange with the judge is kept in a raw log, next to a manifest that names the judge
    model and the prompt version.
    """
    results_path = results if results is not None else at_root(RESULTS_FILE)
    separate_file = out is not None and out.resolve() != results_path.resolve()
    target = out if out is not None and separate_file else results_path
    judge = _judge_config(config, prompt_version)
    case_list, rows = load_cases(cases), load_results(results_path)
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

    data = data_dir if data_dir is not None else at_root(DATA_DIR)
    client = _client(
        rows, judge, data / "runs", results_path, mixing=only_missing, cached=not no_cache
    )
    run_name = judge_run_name(run_id := new_run_id())
    raw_log = RawLog(data / "raw" / f"{run_name}.jsonl")
    if separate_file:
        write_results(target, [_without_judge_grade(row) for row in rows])
    saver = ColumnSaver(target, JUDGE_COLUMNS)
    try:
        with typer.progressbar(length=len(pending), label="Judging") as bar:
            judged = judge_rows(
                rows,
                case_list,
                client,
                judge,
                only_missing=only_missing,
                on_progress=lambda done, total: bar.update(1),
                on_judged=saver.add,
                raw_log=raw_log,
                run_id=run_id,
            )
    finally:
        saver.flush()
    counts = _count(pending, judged)
    write_judge_manifest(
        data / "runs" / f"{run_name}.json",
        run_id=run_id,
        judge=judge,
        results_file=target,
        raw_log=raw_log.path,
        counts=counts,
        only_missing=only_missing,
    )
    typer.echo(f"Saved to {target}")
    typer.echo(f"Raw log: {raw_log.path}")
    _report_outcome(counts)


def _judge_config(config_path: Path | None, prompt_version: str | None) -> JudgeConfig:
    judge = load_evaluation_config(config_path).judge
    if prompt_version is None:
        return judge
    return judge.model_copy(update={"prompt_version": prompt_version})


def _client(
    rows: list[ResultRow],
    judge: JudgeConfig,
    runs_dir: Path,
    results_path: Path,
    *,
    mixing: bool,
    cached: bool,
) -> ChatClient:
    """Check that the run would not mix judges in one file, then build the judge client.

    The cache keeps a reply only when its verdict can be read, so an unparsed reply is
    asked again on the next run instead of being served from disk forever.
    """
    try:
        if mixing:
            check_same_judge(rows, judge, runs_dir, results_path)
        return build_client(load_settings(), dry_run=False, use_cache=cached, accept=_has_a_verdict)
    except (MixedJudgeError, LLMError) as error:
        fail(str(error))


def _has_a_verdict(result: ChatResult) -> bool:
    try:
        parse_verdict(result.text)
    except JudgeParseError:
        return False
    return True


def _first_request(
    row: ResultRow, cases: list[Case], judge: JudgeConfig
) -> tuple[ChatMessage, ...]:
    """Build the messages for ``row``, which also checks that the prompt variant exists."""
    case = next(case for case in cases if case.id == row.id)
    try:
        return build_judge_messages(case, row.respuesta, judge.prompt_version)
    except JudgePromptError as error:
        fail(str(error))


def _without_judge_grade(row: ResultRow) -> ResultRow:
    return row.model_copy(update={"correccion_juez": None, "justificacion_juez": ""})


def _report_skipped(rows: list[ResultRow], cases: list[Case]) -> None:
    known = {case.id for case in cases}
    errors = sum(is_error_answer(row.respuesta) for row in rows)
    placeholders = sum(is_placeholder_answer(row.respuesta) for row in rows)
    orphans = sum(row.id not in known for row in rows)
    if errors:
        typer.echo(f"Error answers skipped: {errors}")
    if placeholders:
        typer.echo(f"Dry-run placeholders skipped: {placeholders}")
    if orphans:
        typer.echo(f"Answers without a case skipped: {orphans}")


def _count(pending: list[ResultRow], judged: list[ResultRow]) -> JudgeCounts:
    """Count how the answers that were sent ended."""
    sent = {row.key for row in pending}
    outcome = [row for row in judged if row.key in sent]
    graded = sum(row.correccion_juez is not None for row in outcome)
    unparsed = sum(row.justificacion_juez.startswith(UNPARSED_MARKER) for row in outcome)
    return JudgeCounts(
        sent=len(outcome),
        graded=graded,
        unparsed=unparsed,
        failed=len(outcome) - graded - unparsed,
    )


def _report_outcome(counts: JudgeCounts) -> None:
    """Summarise the run; exit with an error code when a call to the judge failed."""
    typer.echo(
        f"Answers judged: {counts.sent} (graded {counts.graded}, unparsed {counts.unparsed}, "
        f"failed {counts.failed})"
    )
    if counts.unparsed:
        typer.echo(
            f"Unparsed replies are kept in justificacion_juez after {UNPARSED_MARKER} "
            "and have no grade; they are asked again on the next run."
        )
    if counts.failed:
        fail(
            f"{counts.failed} judge calls failed (see {FAILED_MARKER} notes); "
            "run the command again."
        )
