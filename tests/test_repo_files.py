"""Checks on the data and config files shipped in the repository."""

import csv
from pathlib import Path

import pytest

from rumor_to_fact.domain import CASE_COLUMNS, RESULT_COLUMNS, ModelKind
from rumor_to_fact.settings import load_config, repo_root
from rumor_to_fact.storage.cases import read_cases

ROOT = repo_root()


def header_of(path: Path) -> list[str]:
    with path.open(encoding="utf-8", newline="") as handle:
        return next(csv.reader(handle))


@pytest.mark.parametrize(
    ("name", "columns"),
    [("casos.csv", CASE_COLUMNS), ("resultados.csv", RESULT_COLUMNS)],
)
def test_the_deliverable_csv_files_have_the_required_header(name: str, columns: list[str]) -> None:
    assert header_of(ROOT / name) == columns


def test_the_shipped_config_meets_the_assignment_requirements() -> None:
    config = load_config()

    assert len(config.models) >= 3
    assert {model.kind for model in config.models} == set(ModelKind)
    assert any(model.vendor == "Mistral AI" for model in config.models)


def test_the_shipped_config_points_at_a_system_prompt() -> None:
    config = load_config()

    assert config.system_prompt_file.read_text(encoding="utf-8").strip()


def test_the_demo_fixtures_are_readable_cases() -> None:
    cases = read_cases(ROOT / "examples" / "demo" / "casos_demo.csv")

    assert [case.id for case in cases] == [1, 2, 3, 4, 5]
    assert {case.fenomeno for case in cases} == {"condicional de rumor (demo)"}
    assert all(case.entrada and case.respuesta_esperada and case.criterio for case in cases)


def test_the_demo_fixtures_are_labelled_as_not_part_of_the_dataset() -> None:
    notice = (ROOT / "examples" / "demo" / "README.md").read_text(encoding="utf-8")

    assert "AI-written demo fixtures" in notice
    assert "NOT part of the dataset" in notice
