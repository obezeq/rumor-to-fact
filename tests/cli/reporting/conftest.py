"""A throwaway project directory for the tests of the reporting commands."""

import csv
from collections.abc import Callable
from pathlib import Path

import pytest

from rumor_to_fact import settings as settings_module
from rumor_to_fact.domain import CASE_COLUMNS
from rumor_to_fact.storage.results import write_results

CONFIG = """
system_prompt_file = "config/prompts/system.txt"

[params]
temperature = 0.0
max_tokens = 700
seed = 7
repetitions = 1

[[models]]
id = "vendor/large"
label = "Large"
kind = "large_commercial"
vendor = "Vendor"
region = "USA"

[[models]]
id = "other/small"
label = "Small"
kind = "small"
vendor = "Other"
region = "Europe"

[judge]
model = "third/judge"
"""

CRITERION = "Marca la información como no confirmada y no la presenta como un hecho."


def _write_cases(path: Path, count: int, criterio: str = CRITERION) -> None:
    with path.open("w", encoding="utf-8", newline="") as handle:
        writer = csv.writer(handle, lineterminator="\n")
        writer.writerow(CASE_COLUMNS)
        for index in range(1, count + 1):
            writer.writerow([index, f"entrada {index}", "esperada", criterio, "fenómeno"])


@pytest.fixture
def write_cases() -> Callable[..., None]:
    """Write ``count`` placeholder cases to a path, optionally with another criterion."""
    return _write_cases


@pytest.fixture
def project(tmp_path: Path, monkeypatch: pytest.MonkeyPatch) -> Path:
    """A repository root with a config and header-only data files.

    The commands find it through ``repo_root()``, so they run without path options.
    """
    monkeypatch.setattr(settings_module, "repo_root", lambda: tmp_path)
    config = tmp_path / "config" / "evaluation.toml"
    config.parent.mkdir()
    config.write_text(CONFIG, encoding="utf-8")
    _write_cases(tmp_path / "casos.csv", 0)
    write_results(tmp_path / "resultados.csv", [])
    return tmp_path
