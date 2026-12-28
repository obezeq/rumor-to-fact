"""Checks on the data and config files shipped in the repository."""

import csv
import json
from pathlib import Path
from typing import Any

import httpx
import pytest
import respx
from pydantic import SecretStr

from rumor_to_fact.domain import CASE_COLUMNS, RESULT_COLUMNS, Case, ModelKind
from rumor_to_fact.evaluation.runner import run_evaluation
from rumor_to_fact.llm.openrouter import OpenRouterClient
from rumor_to_fact.settings import Settings, load_config, repo_root
from rumor_to_fact.storage.cases import read_cases

ROOT = repo_root()
CATALOGUE = Path(__file__).parent / "fixtures" / "openrouter_supported_parameters.json"
BASE_URL = "https://openrouter.test/api/v1"
NOT_PARAMETERS = {"model", "messages", "provider"}


def header_of(path: Path) -> list[str]:
    with path.open(encoding="utf-8", newline="") as handle:
        return next(csv.reader(handle))


@pytest.mark.parametrize(
    ("name", "columns"),
    [
        ("casos.csv", CASE_COLUMNS),
        ("resultados.csv", RESULT_COLUMNS),
        ("data/synthetic/casos.csv", CASE_COLUMNS),
        ("data/synthetic/resultados.csv", RESULT_COLUMNS),
    ],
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


def test_the_shipped_case_groups_hold_every_case_once() -> None:
    groups = load_config().case_groups
    ids = [case.id for case in read_cases(ROOT / "casos.csv")]

    assert sorted(number for group in groups for number in group.cases) == sorted(ids)
    assert [group.cases for group in groups if group.control] == [[13, 14, 15]]


def test_the_demo_fixtures_are_readable_cases() -> None:
    cases = read_cases(ROOT / "examples" / "demo" / "casos_demo.csv")

    assert [case.id for case in cases] == [1, 2, 3, 4, 5]
    assert {case.fenomeno for case in cases} == {"tarea de juguete (demo)"}
    assert all(case.entrada and case.respuesta_esperada and case.criterio for case in cases)


def test_the_demo_fixtures_are_labelled_as_not_part_of_the_dataset() -> None:
    notice = (ROOT / "examples" / "demo" / "README.md").read_text(encoding="utf-8")

    assert "AI-written demo fixtures" in notice
    assert "NOT part of the dataset" in notice


def sent_payloads() -> list[dict[str, Any]]:
    """Run one toy case through the shipped config and return what each request carried."""
    config = load_config()
    settings = Settings(
        _env_file=None, openrouter_api_key=SecretStr("fake-key"), openrouter_base_url=BASE_URL
    )
    case = Case(id=1, entrada="e", respuesta_esperada="r", criterio="c", fenomeno="f")
    reply = {"choices": [{"finish_reason": "stop", "message": {"content": "ok"}}]}
    with respx.mock() as router:
        route = router.post(f"{BASE_URL}/chat/completions")
        route.mock(return_value=httpx.Response(200, json=reply))
        run_evaluation([case], config, OpenRouterClient(settings), system_prompt="s", run_id="r")
        return [json.loads(call.request.content) for call in route.calls]


def test_every_parameter_sent_is_supported_by_every_configured_model() -> None:
    supported: dict[str, list[str]] = json.loads(CATALOGUE.read_text(encoding="utf-8"))["models"]

    for payload in sent_payloads():
        model = payload["model"]
        assert model in supported, (
            f"{model} is not in {CATALOGUE.name}: add its supported_parameters from the "
            "OpenRouter model catalogue"
        )
        unsupported = set(payload) - NOT_PARAMETERS - set(supported[model])
        assert not unsupported, f"{model} does not list {sorted(unsupported)}"


def test_the_shipped_config_asks_providers_to_honour_every_parameter() -> None:
    assert all(payload["provider"] == {"require_parameters": True} for payload in sent_payloads())
