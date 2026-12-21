"""Checks of ``rtf run``; they never touch the network."""

import json
import shutil
from pathlib import Path

import pytest
from typer.testing import CliRunner

from rumor_to_fact.cli import run as run_module
from rumor_to_fact.cli.app import app
from rumor_to_fact.domain import CASE_COLUMNS, Grade
from rumor_to_fact.llm.base import ChatRequest
from rumor_to_fact.llm.fake import FakeChatClient
from rumor_to_fact.settings import Settings, repo_root
from rumor_to_fact.storage.results import read_results, write_results

runner = CliRunner()

DEMO_CASES = repo_root() / "examples" / "demo" / "casos_demo.csv"
CONFIG = """
system_prompt_file = "{prompt}"

[params]
repetitions = 2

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


class Workspace:
    """A temporary folder with demo cases, a config and the places a run writes to."""

    def __init__(self, root: Path) -> None:
        self.cases = root / "casos.csv"
        self.out = root / "resultados.csv"
        self.data = root / "data"
        self.config = root / "evaluation.toml"
        prompt = root / "system.txt"
        prompt.write_text("Responde en español.\n", encoding="utf-8")
        self.config.write_text(CONFIG.format(prompt=prompt.as_posix()), encoding="utf-8")
        shutil.copyfile(DEMO_CASES, self.cases)

    def args(self, *extra: str) -> list[str]:
        return [
            "run",
            "--cases",
            str(self.cases),
            "--out",
            str(self.out),
            "--config",
            str(self.config),
            "--data-dir",
            str(self.data),
            *extra,
        ]


@pytest.fixture
def workspace(tmp_path: Path) -> Workspace:
    return Workspace(tmp_path)


def test_the_app_lists_the_run_command() -> None:
    result = runner.invoke(app, ["--help"])

    assert result.exit_code == 0
    assert "run" in result.output


def test_the_help_names_every_option() -> None:
    result = runner.invoke(app, ["run", "--help"], terminal_width=200)

    assert result.exit_code == 0
    for option in ("--cases", "--out", "--config", "--models", "--data-dir", "--workers"):
        assert option in result.output
    assert "--dry-run" in result.output
    assert "--no-cache" in result.output


def test_a_dry_run_writes_rows_a_raw_log_and_a_manifest(workspace: Workspace) -> None:
    result = runner.invoke(app, workspace.args("--dry-run"))

    rows = read_results(workspace.out)
    (raw_log,) = (workspace.data / "raw").glob("*.jsonl")
    (manifest_file,) = (workspace.data / "runs").glob("*.json")
    assert result.exit_code == 0, result.output
    assert len(rows) == 20
    assert {row.repeticion for row in rows} == {1, 2}
    assert all(row.respuesta.startswith("[DRY RUN]") for row in rows)
    assert len(raw_log.read_text(encoding="utf-8").splitlines()) == 20
    assert json.loads(manifest_file.read_text(encoding="utf-8"))["dry_run"] is True
    assert "20 calls, 0 failed" in result.output


def test_running_again_preserves_the_grades_already_typed(workspace: Workspace) -> None:
    runner.invoke(app, workspace.args("--dry-run"))
    graded = [
        row.model_copy(
            update={"correccion": Grade.INCORRECT, "justificacion": "Justificación de prueba."}
        )
        for row in read_results(workspace.out)
    ]
    write_results(workspace.out, graded)

    result = runner.invoke(app, workspace.args("--dry-run"))

    rerun = read_results(workspace.out)
    assert result.exit_code == 0
    assert [(row.correccion, row.justificacion) for row in rerun] == [
        (Grade.INCORRECT, "Justificación de prueba.")
    ] * 20
    assert list((workspace.data / "runs").glob("*.resultados-before.csv")) == []


def graded_real_answers(workspace: Workspace, monkeypatch: pytest.MonkeyPatch) -> bytes:
    """Fill the results with graded answers; later calls answer something else."""
    monkeypatch.setattr(
        run_module, "build_client", lambda settings, **options: FakeChatClient("Una respuesta.")
    )
    runner.invoke(app, workspace.args())
    graded = [
        row.model_copy(update={"correccion": Grade.CORRECT}) for row in read_results(workspace.out)
    ]
    write_results(workspace.out, graded)
    monkeypatch.setattr(
        run_module, "build_client", lambda settings, **options: FakeChatClient("Otra respuesta.")
    )
    return workspace.out.read_bytes()


def test_a_changed_answer_never_replaces_a_graded_row(
    workspace: Workspace, monkeypatch: pytest.MonkeyPatch
) -> None:
    before = graded_real_answers(workspace, monkeypatch)

    result = runner.invoke(app, workspace.args("--no-cache"))

    assert result.exit_code == 0
    assert workspace.out.read_bytes() == before
    assert "20 graded row(s) kept their stored answer and grades" in result.output
    assert list((workspace.data / "runs").glob("*.resultados-before.csv")) == []


def test_replace_graded_backs_the_file_up_before_a_grade_is_cleared(
    workspace: Workspace, monkeypatch: pytest.MonkeyPatch
) -> None:
    before = graded_real_answers(workspace, monkeypatch)

    result = runner.invoke(app, workspace.args("--replace-graded"))

    (backup,) = (workspace.data / "runs").glob("*.resultados-before.csv")
    assert result.exit_code == 0
    assert backup.read_bytes() == before
    assert "20 graded answer(s) were replaced" in result.output
    assert {row.correccion for row in read_results(workspace.out)} == {None}
    assert {row.respuesta for row in read_results(workspace.out)} == {"Otra respuesta."}


def test_a_dry_run_refuses_a_results_file_with_real_answers(
    workspace: Workspace, monkeypatch: pytest.MonkeyPatch
) -> None:
    before = graded_real_answers(workspace, monkeypatch)

    result = runner.invoke(app, workspace.args("--dry-run"))

    assert result.exit_code == 1
    assert "holds real answers" in result.output
    assert workspace.out.read_bytes() == before


def test_a_relative_config_path_is_read_from_the_current_directory(
    workspace: Workspace, monkeypatch: pytest.MonkeyPatch
) -> None:
    monkeypatch.chdir(workspace.config.parent)
    arguments = [
        workspace.config.name if value == str(workspace.config) else value
        for value in workspace.args("--dry-run")
    ]

    result = runner.invoke(app, arguments)

    assert result.exit_code == 0, result.output
    assert len(read_results(workspace.out)) == 20


def test_a_failed_call_does_not_replace_a_stored_answer(
    workspace: Workspace, monkeypatch: pytest.MonkeyPatch
) -> None:
    runner.invoke(app, workspace.args("--dry-run"))
    before = workspace.out.read_bytes()
    monkeypatch.setattr(run_module, "build_client", lambda settings, **options: FakeChatClient(""))

    result = runner.invoke(app, workspace.args())

    assert result.exit_code == 0
    assert workspace.out.read_bytes() == before
    assert "20 calls, 20 failed" in result.output
    assert "20 failed call(s) or placeholder(s) did not replace" in result.output


def test_grades_saved_while_the_models_answer_are_not_overwritten(
    workspace: Workspace, monkeypatch: pytest.MonkeyPatch
) -> None:
    def grade_everything_then_answer(request: ChatRequest) -> str:
        rows = read_results(workspace.out)
        write_results(
            workspace.out, [row.model_copy(update={"correccion": Grade.CORRECT}) for row in rows]
        )
        return "Una respuesta."

    monkeypatch.setattr(
        run_module, "build_client", lambda settings, **options: FakeChatClient("Una respuesta.")
    )
    runner.invoke(app, workspace.args())
    monkeypatch.setattr(
        run_module,
        "build_client",
        lambda settings, **options: FakeChatClient(grade_everything_then_answer),
    )

    result = runner.invoke(app, workspace.args())

    assert result.exit_code == 0
    assert {row.correccion for row in read_results(workspace.out)} == {Grade.CORRECT}


def test_a_cases_file_with_only_the_header_is_not_an_error(workspace: Workspace) -> None:
    workspace.cases.write_text(",".join(CASE_COLUMNS) + "\n", encoding="utf-8")

    result = runner.invoke(app, workspace.args("--dry-run"))

    assert result.exit_code == 0
    assert "no test cases yet" in result.output
    assert not workspace.out.exists()
    assert not workspace.data.exists()


def test_models_restricts_the_run_to_a_subset(workspace: Workspace) -> None:
    result = runner.invoke(app, workspace.args("--dry-run", "--models", "other/small"))

    assert result.exit_code == 0
    assert {row.modelo for row in read_results(workspace.out)} == {"other/small"}


def test_an_unknown_model_is_reported(workspace: Workspace) -> None:
    result = runner.invoke(app, workspace.args("--dry-run", "--models", "x/unknown"))

    assert result.exit_code == 1
    assert "unknown model(s): x/unknown" in result.output
    assert not workspace.out.exists()


def test_a_real_run_without_an_api_key_is_reported(
    workspace: Workspace, monkeypatch: pytest.MonkeyPatch
) -> None:
    keyless = Settings(_env_file=None, openrouter_api_key=None)
    monkeypatch.setattr(run_module, "load_settings", lambda: keyless)

    result = runner.invoke(app, workspace.args())

    assert result.exit_code == 1
    assert "OPENROUTER_API_KEY" in result.output
    assert not workspace.out.exists()


def test_workers_runs_the_calls_in_a_small_pool(workspace: Workspace) -> None:
    result = runner.invoke(app, workspace.args("--dry-run", "--workers", "4"))

    assert result.exit_code == 0
    assert len(read_results(workspace.out)) == 20


def test_more_than_four_workers_is_rejected(workspace: Workspace) -> None:
    result = runner.invoke(app, workspace.args("--dry-run", "--workers", "5"))

    assert result.exit_code == 2
    assert not workspace.out.exists()


@pytest.mark.parametrize(("flags", "use_cache"), [([], True), (["--no-cache"], False)])
def test_no_cache_turns_the_disk_cache_off(
    workspace: Workspace, monkeypatch: pytest.MonkeyPatch, flags: list[str], use_cache: bool
) -> None:
    seen: list[dict[str, bool]] = []

    def fake_build_client(settings: Settings, **options: bool) -> FakeChatClient:
        seen.append(options)
        return FakeChatClient("Una respuesta.")

    monkeypatch.setattr(run_module, "build_client", fake_build_client)

    result = runner.invoke(app, workspace.args(*flags))

    assert result.exit_code == 0
    assert seen == [{"dry_run": False, "use_cache": use_cache}]


def test_an_interrupted_run_keeps_its_answers_and_says_so(
    workspace: Workspace, monkeypatch: pytest.MonkeyPatch
) -> None:
    calls: list[ChatRequest] = []

    def reply(request: ChatRequest) -> str:
        calls.append(request)
        if len(calls) == 4:
            raise KeyboardInterrupt
        return "Una respuesta."

    monkeypatch.setattr(
        run_module, "build_client", lambda settings, **options: FakeChatClient(reply)
    )

    result = runner.invoke(app, workspace.args())

    assert result.exit_code == 130
    assert "interrupted" in result.output
    assert len(read_results(workspace.out)) == 3
