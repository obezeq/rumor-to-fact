"""The run manifest: a small JSON file that says how a run was produced."""

import hashlib
import json
from datetime import UTC, datetime
from importlib.metadata import version
from pathlib import Path

from rumor_to_fact.domain import ResultRow
from rumor_to_fact.evaluation.runner import is_error_answer
from rumor_to_fact.settings import EvaluationConfig


def write_manifest(
    path: Path,
    *,
    run_id: str,
    config: EvaluationConfig,
    system_prompt: str,
    cases_file: Path,
    raw_log: Path,
    rows: list[ResultRow],
    dry_run: bool,
) -> None:
    """Write the manifest of a run to ``path``, creating its directory.

    The manifest holds what is needed to check that the comparison was fair and to repeat
    it: the system prompt, the shared parameters, the models, a hash of the cases file and
    the call counts. Files are named without their directory, and no secret is written.

    Args:
        path: The JSON file to write.
        run_id: The identifier of the run.
        config: The evaluated models and the shared parameters.
        system_prompt: The system message that every request carried.
        cases_file: The cases CSV that was read.
        raw_log: The JSONL file with the raw records of the run.
        rows: The rows the run produced, one per call.
        dry_run: Whether placeholder answers were used instead of calling the models.
    """
    manifest = {
        "run_id": run_id,
        "created_at": datetime.now(UTC).isoformat(timespec="seconds"),
        "tool": f"rumor-to-fact {version('rumor-to-fact')}",
        "dry_run": dry_run,
        "system_prompt": system_prompt,
        "system_prompt_sha256": hashlib.sha256(system_prompt.encode("utf-8")).hexdigest(),
        "params": config.params.model_dump(mode="json"),
        "models": [model.model_dump(mode="json") for model in config.models],
        "cases": {
            "file": cases_file.name,
            "sha256": hashlib.sha256(cases_file.read_bytes()).hexdigest(),
            "count": len({row.id for row in rows}),
        },
        "calls": {
            "total": len(rows),
            "errors": sum(1 for row in rows if is_error_answer(row.respuesta)),
        },
        "raw_log": raw_log.name,
    }
    path.parent.mkdir(parents=True, exist_ok=True)
    text = json.dumps(manifest, ensure_ascii=False, indent=2)
    path.write_text(f"{text}\n", encoding="utf-8")
