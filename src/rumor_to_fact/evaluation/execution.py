"""The run use case, shared by ``evaluar.py`` and ``rtf run``.

It reads the cases, sends them to the models, merges the answers into the results file
and writes the evidence of the run: the raw log and the manifest.
"""

from collections import Counter
from collections.abc import Callable
from dataclasses import dataclass
from pathlib import Path

from rumor_to_fact.domain import Case, ResultRow, is_placeholder_answer
from rumor_to_fact.evaluation.manifest import write_manifest
from rumor_to_fact.evaluation.merging import MergeOutcome, backup_results, merge_run
from rumor_to_fact.evaluation.paths import RunPaths
from rumor_to_fact.evaluation.runner import new_run_id, run_evaluation
from rumor_to_fact.llm.base import ChatClient
from rumor_to_fact.settings import EvaluationConfig
from rumor_to_fact.storage.cases import CasesFileError, read_cases
from rumor_to_fact.storage.raw_log import RawLog
from rumor_to_fact.storage.results import locked, read_results, write_results

CHECKPOINT_EVERY = 10


class DryRunRefusedError(Exception):
    """A dry run was pointed at a results file that holds real answers."""


@dataclass(frozen=True)
class RunReport:
    """What a finished run did.

    Attributes:
        run_id: The identifier of the run.
        fresh: The rows the run produced, one per call.
        outcome: What merging those rows into the stored results did.
    """

    run_id: str
    fresh: list[ResultRow]
    outcome: MergeOutcome


def execute_run(
    cases_file: Path,
    paths: RunPaths,
    config: EvaluationConfig,
    make_client: Callable[[], ChatClient],
    *,
    dry_run: bool,
    replace_graded: bool = False,
    on_progress: Callable[[int, int], None] | None = None,
    max_workers: int = 1,
) -> RunReport | None:
    """Send every case to every configured model and update the results file.

    The results on disk are read once before any call, so a damaged file stops the run
    before anything is paid for. The answers are merged into the file every
    ``CHECKPOINT_EVERY`` calls and again when the run ends or is interrupted, so a run
    that stops half way keeps what it obtained. Each merge reads the file again inside
    its lock: grades saved while the models were answering are kept.

    Args:
        cases_file: The cases CSV to read.
        paths: The results file and the evidence folders of the run.
        config: The evaluated models, the shared parameters and the system prompt file.
        make_client: Builds the chat client; called only when there are cases to send.
        dry_run: Whether the client returns placeholders instead of model answers.
        replace_graded: Let a new answer replace a row the author has already graded.
        on_progress: Called after each call with the calls finished and the total.
        max_workers: Calls in flight at once.

    Returns:
        The report of the run, or None when the cases file holds no cases.

    Raises:
        DryRunRefusedError: If a dry run targets a results file with real answers.
        TableFileError: If the cases file or the results file cannot be read, or if two
            cases share an id.
        LLMError: If the chat client cannot be built.
        OSError: If a file of the run cannot be read or written.
    """
    cases = read_cases(cases_file)
    if not cases:
        return None
    _check_ids_are_unique(cases, cases_file)
    system_prompt = config.system_prompt_file.read_text(encoding="utf-8").strip()
    _check_target(paths.results, dry_run=dry_run)
    client = make_client()

    run_id = new_run_id()
    raw_log = RawLog(paths.raw_log(run_id))
    saver = _Saver(paths, run_id, replace_graded=replace_graded)
    try:
        fresh = run_evaluation(
            cases,
            config,
            client,
            system_prompt=system_prompt,
            run_id=run_id,
            raw_log=raw_log,
            on_progress=on_progress,
            on_row=saver.add,
            max_workers=max_workers,
        )
    finally:
        saver.flush()
    write_manifest(
        paths.manifest(run_id),
        run_id=run_id,
        config=config,
        system_prompt=system_prompt,
        cases_file=cases_file,
        raw_log=raw_log.path,
        rows=fresh,
        dry_run=dry_run,
    )
    return RunReport(run_id=run_id, fresh=fresh, outcome=saver.outcome)


class _Saver:
    """Merges the rows of a run into the results file a few at a time.

    Attributes:
        outcome: What every merge so far did, taken together.
    """

    def __init__(self, paths: RunPaths, run_id: str, *, replace_graded: bool) -> None:
        self._paths = paths
        self._run_id = run_id
        self._replace_graded = replace_graded
        self._pending: list[ResultRow] = []
        self._backed_up = False
        self.outcome = MergeOutcome(rows=[])

    def add(self, row: ResultRow) -> None:
        """Take the row of a finished call; save when enough of them have gathered."""
        self._pending.append(row)
        if len(self._pending) >= CHECKPOINT_EVERY:
            self.flush()

    def flush(self) -> None:
        """Merge the rows not saved yet into the results file.

        The previous file is copied aside before the first write that removes a grade.
        """
        if not self._pending:
            return
        results = self._paths.results
        with locked(results):
            merged = merge_run(
                read_results(results), self._pending, replace_graded=self._replace_graded
            )
            if merged.cleared_any_grade and not self._backed_up:
                backup_results(results, self._paths.backup(self._run_id))
                self._backed_up = True
            write_results(results, merged.rows)
        self.outcome = self.outcome.then(merged)
        self._pending = []


def _check_ids_are_unique(cases: list[Case], cases_file: Path) -> None:
    """Refuse repeated case ids: rows are stored by id, so one case would hide the other."""
    repeated = [str(id_) for id_, count in Counter(case.id for case in cases).items() if count > 1]
    if repeated:
        raise CasesFileError(
            f"{cases_file} uses these case ids more than once: {', '.join(repeated)}"
        )


def _check_target(results: Path, *, dry_run: bool) -> None:
    """Read the results once; refuse to mix dry-run placeholders with real answers."""
    stored = read_results(results)
    if dry_run and any(not is_placeholder_answer(row.respuesta) for row in stored):
        raise DryRunRefusedError(
            f"{results} holds real answers, and a dry run only writes placeholders: "
            "leave --out unset or point it at another file"
        )
