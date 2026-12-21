from pathlib import Path

from rumor_to_fact.evaluation.paths import resolve_paths
from rumor_to_fact.settings import repo_root


def test_a_real_run_writes_the_deliverable_and_the_evidence_folders() -> None:
    paths = resolve_paths(None, None, dry_run=False)

    assert paths.results == repo_root() / "resultados.csv"
    assert paths.raw_log("run-1") == repo_root() / "data" / "raw" / "run-1.jsonl"
    assert paths.manifest("run-1") == repo_root() / "data" / "runs" / "run-1.json"
    assert paths.backup("run-1") == (repo_root() / "data" / "runs" / "run-1.resultados-before.csv")


def test_a_dry_run_stays_in_a_scratch_folder_by_default() -> None:
    scratch = repo_root() / ".cache" / "dry-run"

    paths = resolve_paths(None, None, dry_run=True)

    assert paths.results == scratch / "resultados.csv"
    assert paths.raw_log("run-1") == scratch / "data" / "raw" / "run-1.jsonl"
    assert paths.manifest("run-1") == scratch / "data" / "runs" / "run-1.json"


def test_explicit_paths_are_honoured(tmp_path: Path) -> None:
    for dry_run in (False, True):
        paths = resolve_paths(tmp_path / "out.csv", tmp_path / "evidence", dry_run=dry_run)

        assert paths.results == tmp_path / "out.csv"
        assert paths.raw_log("run-1") == tmp_path / "evidence" / "raw" / "run-1.jsonl"
