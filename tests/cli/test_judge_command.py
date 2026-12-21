import csv
import sys
from pathlib import Path
from types import ModuleType

import pytest
from pydantic import SecretStr
from typer.testing import CliRunner

from rumor_to_fact.cli import judge as judge_command
from rumor_to_fact.cli.app import app
from rumor_to_fact.domain import CASE_COLUMNS, Grade, ResultRow
from rumor_to_fact.llm.base import ChatClient, ChatRequest, LLMError
from rumor_to_fact.llm.fake import FakeChatClient
from rumor_to_fact.settings import Settings, repo_root
from rumor_to_fact.storage.results import read_results, write_results

runner = CliRunner()

CONFIG = """
system_prompt_file = "config/prompts/system.txt"

[params]

[[models]]
id = "acme/zeta-9000"
label = "Zeta"
kind = "small"
vendor = "Acme"
region = "Europe"

[judge]
model = "judge-vendor/judge-model"
prompt_version = "v1"
"""
CORRECT = '{"grade": "correcta", "reason": "Cumple el criterio."}'


def make_row(case_id: int, **fields: object) -> ResultRow:
    values: dict[str, object] = {
        "id": case_id,
        "modelo": "acme/zeta-9000",
        "tipo_modelo": "small",
        "respuesta": f"Respuesta al caso {case_id}",
        "ejecucion": "run-1",
        **fields,
    }
    return ResultRow.model_validate(values)


class Workspace:
    """Temporary cases, results and config files plus the fake judge behind the command."""

    def __init__(self, directory: Path, monkeypatch: pytest.MonkeyPatch) -> None:
        self.results = directory / "resultados.csv"
        self.cases = directory / "casos.csv"
        self.config = directory / "evaluation.toml"
        self.config.write_text(CONFIG, encoding="utf-8")
        self.write_cases(1, 2, 3)
        self.client = FakeChatClient(CORRECT)
        self.clients_built = 0
        monkeypatch.setattr(judge_command, "build_client", self._build_client)

    def _build_client(self) -> ChatClient:
        self.clients_built += 1
        return self.client

    def write_cases(self, *case_ids: int) -> None:
        with self.cases.open("w", encoding="utf-8", newline="") as handle:
            writer = csv.writer(handle)
            writer.writerow(CASE_COLUMNS)
            for case_id in case_ids:
                writer.writerow(
                    [
                        case_id,
                        f"Entrada de prueba {case_id}",
                        f"Respuesta esperada de prueba {case_id}",
                        f"Criterio de prueba {case_id}",
                        "fenómeno de prueba",
                    ]
                )

    def run(self, *arguments: str) -> tuple[int, str]:
        result = runner.invoke(
            app,
            [
                "judge",
                "--results",
                str(self.results),
                "--cases",
                str(self.cases),
                "--config",
                str(self.config),
                *arguments,
            ],
        )
        return result.exit_code, result.output


@pytest.fixture
def workspace(tmp_path: Path, monkeypatch: pytest.MonkeyPatch) -> Workspace:
    return Workspace(tmp_path, monkeypatch)


def test_judges_the_answers_without_a_judge_grade_and_saves_them(workspace: Workspace) -> None:
    already = make_row(1, correccion_juez=Grade.INCORRECT, justificacion_juez="Ya juzgada.")
    human = make_row(2, correccion=Grade.PARTIAL, justificacion="Mi nota.")
    write_results(workspace.results, [already, human, make_row(3)])

    exit_code, output = workspace.run()

    assert exit_code == 0
    assert len(workspace.client.calls) == 2
    assert read_results(workspace.results) == [
        already,
        human.model_copy(
            update={"correccion_juez": Grade.CORRECT, "justificacion_juez": "Cumple el criterio."}
        ),
        make_row(3, correccion_juez=Grade.CORRECT, justificacion_juez="Cumple el criterio."),
    ]
    assert "Answers judged: 2 (graded 2, unparsed 0, failed 0)" in output


def test_uses_the_judge_model_and_the_prompt_variant_of_the_config(workspace: Workspace) -> None:
    write_results(workspace.results, [make_row(1)])

    workspace.run()

    (request,) = workspace.client.calls
    assert request.model == "judge-vendor/judge-model"
    assert request.messages[0].content == read_prompt("v1")


def test_prompt_version_overrides_the_config(workspace: Workspace) -> None:
    write_results(workspace.results, [make_row(1)])

    exit_code, output = workspace.run("--prompt-version", "v2")

    assert exit_code == 0
    assert workspace.client.calls[0].messages[0].content == read_prompt("v2")
    assert "v2" in output


def test_all_judges_every_answer_again(workspace: Workspace) -> None:
    already = make_row(1, correccion_juez=Grade.INCORRECT, justificacion_juez="Ya juzgada.")
    write_results(workspace.results, [already, make_row(2)])

    exit_code, _ = workspace.run("--all")

    assert exit_code == 0
    assert len(workspace.client.calls) == 2
    assert [row.correccion_juez for row in read_results(workspace.results)] == [
        Grade.CORRECT,
        Grade.CORRECT,
    ]


def test_out_keeps_a_variant_in_its_own_file_and_judges_every_answer_for_it(
    workspace: Workspace, tmp_path: Path
) -> None:
    already = make_row(1, correccion_juez=Grade.INCORRECT, justificacion_juez="Con v1.")
    human = make_row(2, correccion=Grade.PARTIAL, justificacion="Mi nota.")
    write_results(workspace.results, [already, human])
    before = workspace.results.read_bytes()
    variant = tmp_path / "variants" / "resultados_v2.csv"

    exit_code, output = workspace.run("--prompt-version", "v2", "--out", str(variant))

    assert exit_code == 0
    assert workspace.results.read_bytes() == before
    assert len(workspace.client.calls) == 2
    written = read_results(variant)
    assert [row.correccion_juez for row in written] == [Grade.CORRECT, Grade.CORRECT]
    assert [(row.correccion, row.justificacion) for row in written] == [
        (None, ""),
        (Grade.PARTIAL, "Mi nota."),
    ]
    assert str(variant) in output.replace("\n", "")


def test_dry_run_sends_nothing_and_writes_nothing(workspace: Workspace, tmp_path: Path) -> None:
    write_results(workspace.results, [make_row(1), make_row(2, correccion_juez=Grade.CORRECT)])
    before = workspace.results.read_bytes()
    variant = tmp_path / "variant.csv"

    exit_code, output = workspace.run("--dry-run", "--out", str(variant), "--prompt-version", "v2")

    assert exit_code == 0
    assert workspace.clients_built == 0
    assert workspace.results.read_bytes() == before
    assert not variant.exists()
    assert "Dry run" in output
    assert "Answers to judge: 2 of 2" in output
    assert "judge-vendor/judge-model" in output


def test_dry_run_previews_the_first_request_without_naming_the_model(workspace: Workspace) -> None:
    write_results(workspace.results, [make_row(1)])

    _, output = workspace.run("--dry-run")

    assert "<answer_to_grade>\nRespuesta al caso 1\n</answer_to_grade>" in output
    assert "Criterio de prueba 1" in output
    assert "acme/zeta-9000" not in output


def test_header_only_results_are_not_an_error(workspace: Workspace) -> None:
    write_results(workspace.results, [])

    exit_code, output = workspace.run()

    assert exit_code == 0
    assert "No results yet" in output
    assert workspace.clients_built == 0


def test_says_so_when_every_answer_is_already_judged(workspace: Workspace) -> None:
    rows = [make_row(1, correccion_juez=Grade.CORRECT), make_row(2, respuesta="[ERROR: timeout]")]
    write_results(workspace.results, rows)
    before = workspace.results.read_bytes()

    exit_code, output = workspace.run()

    assert exit_code == 0
    assert "Nothing to judge" in output
    assert "Error answers skipped: 1" in output
    assert workspace.clients_built == 0
    assert workspace.results.read_bytes() == before


def test_answers_without_a_case_are_reported_and_left_alone(workspace: Workspace) -> None:
    workspace.write_cases(1)
    write_results(workspace.results, [make_row(1), make_row(2)])

    exit_code, output = workspace.run()

    assert exit_code == 0
    assert len(workspace.client.calls) == 1
    assert "Answers without a case skipped: 1" in output
    assert [row.correccion_juez for row in read_results(workspace.results)] == [
        Grade.CORRECT,
        None,
    ]


def test_an_unreadable_verdict_is_saved_as_unparsed_and_reported(workspace: Workspace) -> None:
    workspace.client = FakeChatClient("The answer looks correct to me.")
    write_results(workspace.results, [make_row(1)])

    exit_code, output = workspace.run()

    assert exit_code == 0
    (row,) = read_results(workspace.results)
    assert row.correccion_juez is None
    assert row.justificacion_juez.startswith("[UNPARSED]")
    assert "unparsed 1" in output


def test_a_failed_call_is_saved_reported_and_ends_with_an_error_code(workspace: Workspace) -> None:
    def reply(request: ChatRequest) -> str:
        if "caso 1" in request.messages[1].content:
            raise LLMError("provider unavailable")
        return CORRECT

    workspace.client = FakeChatClient(reply)
    write_results(workspace.results, [make_row(1), make_row(2)])

    exit_code, output = workspace.run()

    assert exit_code == 1
    first, second = read_results(workspace.results)
    assert first.correccion_juez is None
    assert first.justificacion_juez == "[ERROR] provider unavailable"
    assert second.correccion_juez is Grade.CORRECT
    assert "failed 1" in output


def test_a_human_grade_typed_while_the_judge_runs_is_not_lost(workspace: Workspace) -> None:
    write_results(workspace.results, [make_row(1)])

    def reply(request: ChatRequest) -> str:
        graded = make_row(1, correccion=Grade.PARTIAL, justificacion="Escrita mientras tanto.")
        write_results(workspace.results, [graded])
        return CORRECT

    workspace.client = FakeChatClient(reply)

    exit_code, _ = workspace.run()

    assert exit_code == 0
    assert read_results(workspace.results) == [
        make_row(
            1,
            correccion=Grade.PARTIAL,
            justificacion="Escrita mientras tanto.",
            correccion_juez=Grade.CORRECT,
            justificacion_juez="Cumple el criterio.",
        )
    ]


def test_a_client_that_cannot_be_built_stops_before_anything_is_written(
    workspace: Workspace, monkeypatch: pytest.MonkeyPatch
) -> None:
    def no_key() -> ChatClient:
        raise LLMError("OPENROUTER_API_KEY is not set")

    monkeypatch.setattr(judge_command, "build_client", no_key)
    write_results(workspace.results, [make_row(1)])
    before = workspace.results.read_bytes()

    exit_code, output = workspace.run()

    assert exit_code == 1
    assert "OPENROUTER_API_KEY is not set" in output
    assert workspace.results.read_bytes() == before


def test_an_unknown_prompt_version_is_a_clear_error(workspace: Workspace) -> None:
    write_results(workspace.results, [make_row(1)])
    before = workspace.results.read_bytes()

    exit_code, output = workspace.run("--prompt-version", "v9")

    assert exit_code == 1
    assert "v9" in output
    assert workspace.clients_built == 0
    assert workspace.results.read_bytes() == before


def test_a_broken_results_file_is_a_clear_error(workspace: Workspace) -> None:
    workspace.results.write_text("not,the,right,header\n", encoding="utf-8")

    exit_code, output = workspace.run()

    assert exit_code == 1
    assert "header" in output
    assert workspace.clients_built == 0


def test_an_unreadable_cases_file_is_a_clear_error(workspace: Workspace) -> None:
    write_results(workspace.results, [make_row(1)])
    workspace.cases.unlink()
    workspace.cases.mkdir()

    exit_code, output = workspace.run()

    assert exit_code == 1
    assert "error:" in output
    assert workspace.clients_built == 0


def test_a_missing_config_is_a_clear_error(workspace: Workspace) -> None:
    write_results(workspace.results, [make_row(1)])
    workspace.config.unlink()

    exit_code, output = workspace.run()

    assert exit_code == 1
    assert "config file not found" in output


def test_the_help_lists_every_option() -> None:
    result = runner.invoke(app, ["judge", "--help"], env={"COLUMNS": "200", "NO_COLOR": "1"})

    assert result.exit_code == 0
    for option in (
        "--results",
        "--cases",
        "--config",
        "--prompt-version",
        "--all",
        "--out",
        "--dry-run",
    ):
        assert option in result.output


def test_the_real_client_is_the_openrouter_adapter_behind_the_cache(
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    class OpenRouterClient:
        def __init__(self, settings: Settings) -> None:
            self.settings = settings

    class CachedChatClient:
        def __init__(self, inner: OpenRouterClient) -> None:
            self.inner = inner

    openrouter = ModuleType("rumor_to_fact.llm.openrouter")
    openrouter.OpenRouterClient = OpenRouterClient  # type: ignore[attr-defined]
    cache = ModuleType("rumor_to_fact.llm.cache")
    cache.CachedChatClient = CachedChatClient  # type: ignore[attr-defined]
    monkeypatch.setitem(sys.modules, openrouter.__name__, openrouter)
    monkeypatch.setitem(sys.modules, cache.__name__, cache)
    settings = Settings(openrouter_api_key=SecretStr("test-key-123"))
    monkeypatch.setattr(judge_command, "load_settings", lambda: settings)

    client = judge_command.build_client()

    assert isinstance(client, CachedChatClient)
    assert isinstance(client.inner, OpenRouterClient)
    assert client.inner.settings is settings


def read_prompt(version: str) -> str:
    path = repo_root() / "config" / "prompts" / f"judge_{version}.md"
    return path.read_text(encoding="utf-8").strip()
