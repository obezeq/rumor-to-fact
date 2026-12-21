"""Where a run reads and writes: the results file and the evidence folders."""

from dataclasses import dataclass
from pathlib import Path

from rumor_to_fact.settings import repo_root


@dataclass(frozen=True)
class RunPaths:
    """The files one run writes.

    Attributes:
        results: The results CSV the run is merged into.
        data_dir: The folder that holds ``raw/`` (raw logs) and ``runs/`` (manifests).
    """

    results: Path
    data_dir: Path

    def raw_log(self, run_id: str) -> Path:
        """Return the JSONL file with one raw record per call of the run."""
        return self.data_dir / "raw" / f"{run_id}.jsonl"

    def manifest(self, run_id: str) -> Path:
        """Return the JSON file that describes the run."""
        return self.data_dir / "runs" / f"{run_id}.json"

    def backup(self, run_id: str) -> Path:
        """Return where the previous results are copied when the run clears a grade."""
        return self.data_dir / "runs" / f"{run_id}.resultados-before.csv"


def resolve_paths(out: Path | None, data_dir: Path | None, *, dry_run: bool) -> RunPaths:
    """Return the paths of a run, filling in the defaults.

    A real run defaults to ``resultados.csv`` and ``data/`` at the repository root. A dry
    run defaults to the git-ignored ``.cache/dry-run/`` folder instead, so placeholder
    answers never reach the deliverable or the committed evidence by accident.
    """
    base = repo_root() / ".cache" / "dry-run" if dry_run else repo_root()
    return RunPaths(
        results=out if out is not None else base / "resultados.csv",
        data_dir=data_dir if data_dir is not None else base / "data",
    )
