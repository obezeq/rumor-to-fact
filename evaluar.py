"""Run every test case in casos.csv through every configured model and save the answers.

    uv run python evaluar.py              # real run: calls the OpenRouter API
    uv run python evaluar.py --dry-run    # offline rehearsal with placeholder answers

The comparison is fair by construction: every model receives the same system prompt and
the same sampling parameters, both read from config/evaluation.toml. The API key is read
from .env and is never printed, logged or written to any file.
"""

import argparse
import sys
from pathlib import Path

from rumor_to_fact.evaluation.manifest import write_manifest
from rumor_to_fact.evaluation.merging import backup_results, merge_run
from rumor_to_fact.evaluation.paths import resolve_paths
from rumor_to_fact.evaluation.runner import is_error_answer, new_run_id, run_evaluation
from rumor_to_fact.evaluation.wiring import ModelSelectionError, build_client, select_models
from rumor_to_fact.llm.base import LLMError
from rumor_to_fact.settings import ConfigError, load_config, load_settings, repo_root
from rumor_to_fact.storage.cases import read_cases
from rumor_to_fact.storage.raw_log import RawLog
from rumor_to_fact.storage.results import read_results, write_results
from rumor_to_fact.storage.table import TableFileError


def parse_args(argv: list[str] | None) -> argparse.Namespace:
    """Parse the command-line options."""
    parser = argparse.ArgumentParser(description="Run the test cases through the models.")
    add = parser.add_argument
    add("--cases", type=Path, default=repo_root() / "casos.csv", help="test cases CSV")
    add("--out", type=Path, help="results CSV to update (default: resultados.csv)")
    add("--config", type=Path, default=Path("config/evaluation.toml"), help="models and params")
    add("--models", nargs="+", action="extend", metavar="ID", help="run only these model ids")
    add("--data-dir", type=Path, help="folder for raw logs and run manifests (default: data)")
    add("--dry-run", action="store_true", help="placeholder answers: no network, no API key")
    add("--no-cache", action="store_true", help="call the API even for requests seen before")
    return parser.parse_args(argv)


def show_progress(done: int, total: int) -> None:
    """Print a progress counter that rewrites its own line."""
    print(f"\r  {done}/{total} calls", end="\n" if done == total else "", flush=True)


def main(argv: list[str] | None = None) -> int:
    """Run the evaluation and return the process exit code."""
    args = parse_args(argv)
    # A dry run writes to .cache/dry-run/ unless told otherwise, never to the deliverable.
    paths = resolve_paths(args.out, args.data_dir, dry_run=args.dry_run)
    try:
        # 1. Settings (the API key, from .env) and the evaluation config (models, params).
        settings = load_settings()
        config = select_models(load_config(args.config), args.models)
        system_prompt = config.system_prompt_file.read_text(encoding="utf-8").strip()

        # 2. The test cases, and the results already on disk (they may hold grades).
        cases = read_cases(args.cases)
        if not cases:
            print(f"{args.cases} holds no test cases yet (only the header): nothing to run.")
            return 0
        existing = read_results(paths.results)

        # 3. The chat client: OpenRouter behind a disk cache, or an offline placeholder.
        client = build_client(settings, dry_run=args.dry_run, use_cache=not args.no_cache)

        # 4. Every case goes to every model with the same system prompt and parameters.
        #    Each call is appended to the raw log at once; a call that fails or comes back
        #    empty becomes an "[ERROR: ...]" row and the run goes on.
        run_id = new_run_id()
        raw_log = RawLog(paths.raw_log(run_id))
        fresh = run_evaluation(
            cases,
            config,
            client,
            system_prompt=system_prompt,
            run_id=run_id,
            raw_log=raw_log,
            on_progress=show_progress,
        )

        # 5. Merge into the results on disk: an unchanged answer keeps its grades and a
        #    failed call never replaces a stored answer. If a graded answer did change,
        #    the previous file is copied aside before it is overwritten.
        outcome = merge_run(existing, fresh)
        if outcome.cleared_grades:
            backup_results(paths.results, paths.backup(run_id))
            print(
                f"WARNING: {outcome.cleared_grades} graded answer(s) changed and lost their grade."
            )
            print(f"The previous results were copied to {paths.backup(run_id)}")
        write_results(paths.results, outcome.rows)

        # 6. The manifest records how the run was produced: prompt, parameters, models.
        write_manifest(
            paths.manifest(run_id),
            run_id=run_id,
            config=config,
            system_prompt=system_prompt,
            cases_file=args.cases,
            raw_log=raw_log.path,
            rows=fresh,
            dry_run=args.dry_run,
        )
    except (ConfigError, TableFileError, ModelSelectionError, LLMError, OSError) as error:
        print(f"error: {error}", file=sys.stderr)
        return 1

    failed = sum(1 for row in fresh if is_error_answer(row.respuesta))
    print(f"Run {run_id}: {len(fresh)} calls, {failed} failed.")
    print(f"Results:  {paths.results} ({len(outcome.rows)} rows)")
    print(f"Raw log:  {raw_log.path}")
    print(f"Manifest: {paths.manifest(run_id)}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
