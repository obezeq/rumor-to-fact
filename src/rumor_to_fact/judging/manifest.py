"""The manifest of a judge run, and the check that one file is graded by one judge.

A judge run ``<run id>`` leaves ``data/raw/judge-<run id>.jsonl`` (one record per exchange)
and ``data/runs/judge-<run id>.json`` (this manifest). Together they say which model and
which prompt produced the judge columns of a results file.
"""

import hashlib
import json
from dataclasses import asdict, dataclass
from datetime import UTC, datetime
from importlib.metadata import version
from pathlib import Path

from rumor_to_fact.domain import ResultRow
from rumor_to_fact.judging.prompts import load_judge_instructions
from rumor_to_fact.settings import JudgeConfig

_PREFIX = "judge-"


class MixedJudgeError(Exception):
    """Filling the missing grades would mix two judges or two prompt versions in one file."""


@dataclass(frozen=True)
class JudgeCounts:
    """How the answers sent in one judge run ended."""

    sent: int
    graded: int
    unparsed: int
    failed: int


def judge_run_name(run_id: str) -> str:
    """Return the file stem of a judge run, which sets it apart from an evaluation run."""
    return f"{_PREFIX}{run_id}"


def write_judge_manifest(
    path: Path,
    *,
    run_id: str,
    judge: JudgeConfig,
    results_file: Path,
    raw_log: Path,
    counts: JudgeCounts,
    only_missing: bool,
) -> None:
    """Write the manifest of a judge run to ``path``, creating its directory.

    Files are named without their directory, and no secret is written.

    Args:
        path: The JSON file to write.
        run_id: The identifier of the judge run.
        judge: The judge model, its prompt version and its parameters.
        results_file: The results CSV whose judge columns the run wrote.
        raw_log: The JSONL file with the exchanges of the run.
        counts: How the answers that were sent ended.
        only_missing: Whether only the answers without a judge grade were sent.

    Raises:
        JudgePromptError: If the prompt version of ``judge`` has no prompt file.
    """
    instructions = load_judge_instructions(judge.prompt_version)
    manifest = {
        "run_id": run_id,
        "kind": "judge",
        "created_at": datetime.now(UTC).isoformat(timespec="seconds"),
        "tool": f"rumor-to-fact {version('rumor-to-fact')}",
        "models": [judge.model],
        "params": {
            "prompt_version": judge.prompt_version,
            "temperature": judge.temperature,
            "max_tokens": judge.max_tokens,
        },
        "prompt_sha256": hashlib.sha256(instructions.encode("utf-8")).hexdigest(),
        "results_file": results_file.name,
        "only_missing": only_missing,
        "answers": asdict(counts),
        "raw_log": raw_log.name,
    }
    path.parent.mkdir(parents=True, exist_ok=True)
    text = json.dumps(manifest, ensure_ascii=False, indent=2)
    path.write_text(f"{text}\n", encoding="utf-8")


def check_same_judge(
    rows: list[ResultRow], judge: JudgeConfig, runs_dir: Path, results_file: Path
) -> None:
    """Refuse to fill missing judge grades with another judge or prompt version.

    The latest judge manifest written for ``results_file`` says who graded the rows that
    already have a judge grade. Without such grades or without a readable manifest there
    is nothing to compare.

    Raises:
        MixedJudgeError: If that manifest names another model or another prompt version.
    """
    if all(row.correccion_juez is None for row in rows):
        return
    previous = _last_judge(runs_dir, results_file.name)
    current = (judge.model, judge.prompt_version)
    if previous is None or previous == current:
        return
    raise MixedJudgeError(
        f"the judge grades in {results_file} were written by {previous[0]} with prompt "
        f"{previous[1]}; filling the missing ones with {current[0]} and prompt {current[1]} "
        "would mix them. Use --all to judge every answer again, or --out to keep this "
        "variant in its own file."
    )


def _last_judge(runs_dir: Path, results_name: str) -> tuple[str, str] | None:
    """Return the model and prompt version of the latest judge run on a results file."""
    for path in sorted(runs_dir.glob(f"{_PREFIX}*.json"), reverse=True):
        try:
            manifest = json.loads(path.read_text(encoding="utf-8"))
            if manifest["results_file"] == results_name:
                return (str(manifest["models"][0]), str(manifest["params"]["prompt_version"]))
        except (OSError, ValueError, KeyError, IndexError, TypeError):
            continue
    return None
