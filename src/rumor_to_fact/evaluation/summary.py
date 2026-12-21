"""The human-readable summary printed at the end of a run."""

from rumor_to_fact.domain import ResultRow, error_answer, is_error_answer
from rumor_to_fact.evaluation.merging import MergeOutcome
from rumor_to_fact.evaluation.paths import RunPaths
from rumor_to_fact.evaluation.runner import TRUNCATED


def describe_run(
    run_id: str, fresh: list[ResultRow], outcome: MergeOutcome, paths: RunPaths
) -> list[str]:
    """Return the lines that tell the author what a run did and where it wrote.

    Args:
        run_id: The identifier of the run.
        fresh: The rows the run produced, one per call.
        outcome: What merging those rows into the stored results did.
        paths: Where the run wrote its files.
    """
    failed = sum(1 for row in fresh if is_error_answer(row.respuesta))
    truncated = sum(1 for row in fresh if row.respuesta == error_answer(TRUNCATED))
    detail = f" ({truncated} {TRUNCATED})" if truncated else ""
    lines = [f"Run {run_id}: {len(fresh)} calls, {failed} failed{detail}."]
    backup = f"the previous results were copied to {paths.backup(run_id)}"
    if outcome.kept_graded:
        lines.append(
            f"{outcome.kept_graded} graded row(s) kept their stored answer and grades; the new "
            "answers are in the raw log only (use --replace-graded to replace them)."
        )
    if outcome.cleared_grades:
        lines.append(
            f"WARNING: {outcome.cleared_grades} graded answer(s) were replaced and lost their "
            f"grade; {backup}"
        )
    if outcome.cleared_judge_grades:
        lines.append(
            f"WARNING: {outcome.cleared_judge_grades} answer(s) changed and lost their judge "
            f"grade; {backup}"
        )
    if outcome.kept_answers:
        lines.append(
            f"{outcome.kept_answers} failed call(s) or placeholder(s) did not replace the "
            "answers already stored."
        )
    lines.append(f"Results:  {paths.results} ({len(outcome.rows)} rows)")
    lines.append(f"Raw log:  {paths.raw_log(run_id)}")
    lines.append(f"Manifest: {paths.manifest(run_id)}")
    return lines
