"""Run every test case in casos.csv through every configured model and save the answers.

    uv sync                               # once: install the locked environment
    uv run python evaluar.py              # real run: calls the OpenRouter API
    uv run python evaluar.py --dry-run    # offline rehearsal with placeholder answers

The script must be run with "uv run" after "uv sync", because its steps live in the
rumor_to_fact package installed by uv. The comparison is fair by construction: every model
receives the same system prompt and the same parameters, both read from
config/evaluation.toml. The API key is read from .env and is never printed, logged or
written to any file.

Where each step of the assignment lives:

    read casos.csv                  src/rumor_to_fact/storage/cases.py (read_cases)
    system prompt + case input      src/rumor_to_fact/evaluation/runner.py (build_messages)
    same parameters for all models  src/rumor_to_fact/evaluation/runner.py (_plan)
    the HTTP request to OpenRouter  src/rumor_to_fact/llm/openrouter.py (_payload, complete)
    the API key, from .env          src/rumor_to_fact/settings.py (load_settings)
    merge into resultados.csv       src/rumor_to_fact/evaluation/merging.py (merge_run)
    write resultados.csv            src/rumor_to_fact/storage/results.py (write_results)
    the steps in order              src/rumor_to_fact/evaluation/execution.py (execute_run)
"""

import argparse
import sys
from pathlib import Path

from rumor_to_fact.evaluation.execution import DryRunRefusedError, execute_run
from rumor_to_fact.evaluation.paths import resolve_paths
from rumor_to_fact.evaluation.summary import describe_run
from rumor_to_fact.evaluation.wiring import ModelSelectionError, build_client, select_models
from rumor_to_fact.llm.base import LLMError
from rumor_to_fact.settings import ConfigError, load_config, load_settings, repo_root
from rumor_to_fact.storage.table import TableFileError

INTERRUPTED_EXIT_CODE = 130


def parse_args(argv: list[str] | None) -> argparse.Namespace:
    """Parse the command-line options."""
    parser = argparse.ArgumentParser(description="Run the test cases through the models.")
    add = parser.add_argument
    add("--cases", type=Path, default=repo_root() / "casos.csv", help="test cases CSV")
    add("--out", type=Path, help="results CSV to update (default: resultados.csv)")
    add("--config", type=Path, help="models and params (default: config/evaluation.toml)")
    add("--models", nargs="+", action="extend", metavar="ID", help="run only these model ids")
    add("--data-dir", type=Path, help="folder for raw logs and run manifests (default: data)")
    add("--dry-run", action="store_true", help="placeholder answers: no network, no API key")
    add("--no-cache", action="store_true", help="call the API even for requests seen before")
    add(
        "--replace-graded",
        action="store_true",
        help="let new answers replace rows already graded by hand (a backup is kept)",
    )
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

        # 2. The run itself. It reads the cases and the results already on disk, builds
        #    the chat client (OpenRouter behind a disk cache, or an offline placeholder),
        #    and sends every case to every model with the same system prompt and the same
        #    parameters. A call that fails, comes back empty or is cut at the token limit
        #    becomes an "[ERROR: ...]" row and the run goes on. Answers are merged into
        #    the results file every few calls: a row graded by hand keeps its answer and
        #    its grades, and a failed call never replaces a stored answer.
        report = execute_run(
            args.cases,
            paths,
            config,
            lambda: build_client(settings, dry_run=args.dry_run, use_cache=not args.no_cache),
            dry_run=args.dry_run,
            replace_graded=args.replace_graded,
            on_progress=show_progress,
        )
    except KeyboardInterrupt:
        print(f"\ninterrupted: the answers obtained so far were saved to {paths.results}")
        return INTERRUPTED_EXIT_CODE
    except (
        ConfigError,
        TableFileError,
        ModelSelectionError,
        DryRunRefusedError,
        LLMError,
        OSError,
    ) as error:
        print(f"error: {error}", file=sys.stderr)
        return 1

    if report is None:
        print(f"{args.cases} holds no test cases yet (only the header): nothing to run.")
        return 0
    print("\n".join(describe_run(report.run_id, report.fresh, report.outcome, paths)))
    return 0


if __name__ == "__main__":
    sys.exit(main())
