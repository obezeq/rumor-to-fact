"""End-to-end checks of the ``evaluar.py`` deliverable; they never touch the network."""

import importlib.util
import json
import shutil
import subprocess
import sys
from pathlib import Path
from types import ModuleType
from typing import Any

import pytest

from rumor_to_fact.domain import CASE_COLUMNS, RESULT_COLUMNS, Grade, ResultRow
from rumor_to_fact.llm.base import ChatRequest
from rumor_to_fact.llm.fake import FakeChatClient
from rumor_to_fact.settings import Settings, repo_root
from rumor_to_fact.storage.results import read_results, write_results

SCRIPT = repo_root() / "evaluar.py"
DEMO_CASES = repo_root() / "examples" / "demo" / "casos_demo.csv"
CONFIG = """
system_prompt_file = "{prompt}"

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


@pytest.fixture(scope="module")
def evaluar() -> ModuleType:
    spec = importlib.util.spec_from_file_location("evaluar", SCRIPT)
    assert spec is not None
    assert spec.loader is not None
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return module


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

    def raw_logs(self) -> list[Path]:
        return sorted((self.data / "raw").glob("*.jsonl"))

    def manifests(self) -> list[Path]:
        return sorted((self.data / "runs").glob("*.json"))

    def backups(self) -> list[Path]:
        return sorted((self.data / "runs").glob("*.resultados-before.csv"))


@pytest.fixture
def workspace(tmp_path: Path) -> Workspace:
    return Workspace(tmp_path)


def test_a_dry_run_writes_one_row_per_case_and_model(
    evaluar: ModuleType, workspace: Workspace
) -> None:
    exit_code = evaluar.main(workspace.args("--dry-run"))

    rows = read_results(workspace.out)
    assert exit_code == 0
    assert len(rows) == 10
    assert {row.modelo for row in rows} == {"vendor/large", "other/small"}
    assert {row.id for row in rows} == {1, 2, 3, 4, 5}
    assert all(row.respuesta.startswith("[DRY RUN]") for row in rows)
    assert all(row.correccion is None and row.correccion_juez is None for row in rows)


def test_a_dry_run_leaves_a_raw_log_and_a_manifest(
    evaluar: ModuleType, workspace: Workspace
) -> None:
    evaluar.main(workspace.args("--dry-run"))

    (raw_log,) = workspace.raw_logs()
    (manifest_file,) = workspace.manifests()
    records = [json.loads(line) for line in raw_log.read_text(encoding="utf-8").splitlines()]
    manifest: dict[str, Any] = json.loads(manifest_file.read_text(encoding="utf-8"))
    run_ids = {row.ejecucion for row in read_results(workspace.out)}
    assert len(records) == 10
    assert {record["run_id"] for record in records} == run_ids == {manifest["run_id"]}
    assert raw_log.stem == manifest_file.stem == manifest["run_id"]
    assert manifest["dry_run"] is True
    assert manifest["system_prompt"] == "Responde en español."
    assert manifest["calls"] == {"total": 10, "errors": 0}
    assert manifest["raw_log"] == raw_log.name


def test_every_model_receives_the_same_prompt_and_parameters(
    evaluar: ModuleType, workspace: Workspace
) -> None:
    evaluar.main(workspace.args("--dry-run"))

    (raw_log,) = workspace.raw_logs()
    records = [json.loads(line) for line in raw_log.read_text(encoding="utf-8").splitlines()]

    def requests_of(model: str) -> list[dict[str, Any]]:
        return [
            {key: value for key, value in record["request"].items() if key != "model"}
            for record in records
            if record["model"] == model
        ]

    assert requests_of("vendor/large") == requests_of("other/small")
    assert requests_of("vendor/large")[0]["messages"][0] == {
        "role": "system",
        "content": "Responde en español.",
    }


def test_running_again_preserves_the_grades_already_typed(
    evaluar: ModuleType, workspace: Workspace
) -> None:
    evaluar.main(workspace.args("--dry-run"))
    graded = [
        row.model_copy(
            update={
                "correccion": Grade.PARTIAL,
                "justificacion": "Justificación de prueba, con «comillas».",
                "correccion_juez": Grade.CORRECT,
                "justificacion_juez": "Cumple el criterio, con matices.",
            }
        )
        for row in read_results(workspace.out)
    ]
    write_results(workspace.out, graded)

    exit_code = evaluar.main(workspace.args("--dry-run"))

    rerun = read_results(workspace.out)
    assert exit_code == 0
    assert [row.model_dump(exclude={"ejecucion"}) for row in rerun] == [
        row.model_dump(exclude={"ejecucion"}) for row in graded
    ]
    assert {row.ejecucion for row in rerun}.isdisjoint({row.ejecucion for row in graded})
    assert workspace.backups() == []


STORED = ResultRow(
    id=1,
    modelo="vendor/large",
    tipo_modelo="large_commercial",
    respuesta="Una respuesta anterior, ya corregida.",
    correccion=Grade.CORRECT,
    ejecucion="older-run",
)


def test_a_changed_answer_never_replaces_a_graded_row(
    evaluar: ModuleType,
    workspace: Workspace,
    monkeypatch: pytest.MonkeyPatch,
    capsys: pytest.CaptureFixture[str],
) -> None:
    write_results(workspace.out, [STORED])
    monkeypatch.setattr(
        evaluar, "build_client", lambda settings, **options: FakeChatClient("Otra respuesta.")
    )

    exit_code = evaluar.main(workspace.args())

    assert exit_code == 0
    assert STORED in read_results(workspace.out)
    assert workspace.backups() == []
    assert "1 graded row(s) kept their stored answer and grades" in capsys.readouterr().out


def test_replace_graded_backs_the_file_up_before_a_grade_is_cleared(
    evaluar: ModuleType,
    workspace: Workspace,
    monkeypatch: pytest.MonkeyPatch,
    capsys: pytest.CaptureFixture[str],
) -> None:
    write_results(workspace.out, [STORED])
    before = workspace.out.read_bytes()
    monkeypatch.setattr(
        evaluar, "build_client", lambda settings, **options: FakeChatClient("Otra respuesta.")
    )

    exit_code = evaluar.main(workspace.args("--replace-graded"))

    (backup,) = workspace.backups()
    assert exit_code == 0
    assert backup.read_bytes() == before
    assert {row.correccion for row in read_results(workspace.out)} == {None}
    assert "1 graded answer(s) were replaced" in capsys.readouterr().out


def test_a_dry_run_refuses_a_results_file_with_real_answers(
    evaluar: ModuleType, workspace: Workspace, capsys: pytest.CaptureFixture[str]
) -> None:
    write_results(workspace.out, [STORED])
    before = workspace.out.read_bytes()

    exit_code = evaluar.main(workspace.args("--dry-run"))

    assert exit_code == 1
    assert "holds real answers" in capsys.readouterr().err
    assert workspace.out.read_bytes() == before
    assert workspace.raw_logs() == []


def test_an_interrupted_run_keeps_its_answers_and_says_so(
    evaluar: ModuleType,
    workspace: Workspace,
    monkeypatch: pytest.MonkeyPatch,
    capsys: pytest.CaptureFixture[str],
) -> None:
    calls: list[ChatRequest] = []

    def reply(request: ChatRequest) -> str:
        calls.append(request)
        if len(calls) == 4:
            raise KeyboardInterrupt
        return "Una respuesta."

    monkeypatch.setattr(evaluar, "build_client", lambda settings, **options: FakeChatClient(reply))

    exit_code = evaluar.main(workspace.args())

    assert exit_code == 130
    assert len(read_results(workspace.out)) == 3
    assert "interrupted" in capsys.readouterr().out


def test_a_cases_file_with_only_the_header_is_not_an_error(
    evaluar: ModuleType, workspace: Workspace, capsys: pytest.CaptureFixture[str]
) -> None:
    workspace.cases.write_text(",".join(CASE_COLUMNS) + "\n", encoding="utf-8")

    exit_code = evaluar.main(workspace.args("--dry-run"))

    assert exit_code == 0
    assert "no test cases yet" in capsys.readouterr().out
    assert not workspace.out.exists()
    assert not workspace.data.exists()


def test_models_restricts_the_run_to_a_subset(evaluar: ModuleType, workspace: Workspace) -> None:
    evaluar.main(workspace.args("--dry-run", "--models", "other/small"))

    assert {row.modelo for row in read_results(workspace.out)} == {"other/small"}


def test_an_unknown_model_is_reported(
    evaluar: ModuleType, workspace: Workspace, capsys: pytest.CaptureFixture[str]
) -> None:
    exit_code = evaluar.main(workspace.args("--dry-run", "--models", "x/unknown"))

    assert exit_code == 1
    assert "unknown model(s): x/unknown" in capsys.readouterr().err
    assert not workspace.out.exists()


def test_a_missing_cases_file_is_reported(
    evaluar: ModuleType, workspace: Workspace, capsys: pytest.CaptureFixture[str]
) -> None:
    workspace.cases.unlink()

    exit_code = evaluar.main(workspace.args("--dry-run"))

    assert exit_code == 1
    assert "file not found" in capsys.readouterr().err


def test_a_damaged_results_file_stops_the_run_before_any_call(
    evaluar: ModuleType, workspace: Workspace, capsys: pytest.CaptureFixture[str]
) -> None:
    workspace.out.write_text("not,the,right,header\n", encoding="utf-8")

    exit_code = evaluar.main(workspace.args("--dry-run"))

    assert exit_code == 1
    assert "header" in capsys.readouterr().err
    assert workspace.raw_logs() == []
    assert workspace.out.read_text(encoding="utf-8") == "not,the,right,header\n"


def test_a_real_run_without_an_api_key_is_reported(
    evaluar: ModuleType,
    workspace: Workspace,
    monkeypatch: pytest.MonkeyPatch,
    capsys: pytest.CaptureFixture[str],
) -> None:
    keyless = Settings(_env_file=None, openrouter_api_key=None)
    monkeypatch.setattr(evaluar, "load_settings", lambda: keyless)

    exit_code = evaluar.main(workspace.args())

    assert exit_code == 1
    assert "OPENROUTER_API_KEY" in capsys.readouterr().err
    assert not workspace.out.exists()


@pytest.mark.parametrize(("flags", "use_cache"), [([], True), (["--no-cache"], False)])
def test_no_cache_turns_the_disk_cache_off(
    evaluar: ModuleType,
    workspace: Workspace,
    monkeypatch: pytest.MonkeyPatch,
    flags: list[str],
    use_cache: bool,
) -> None:
    seen: list[dict[str, bool]] = []

    def fake_build_client(settings: Settings, **options: bool) -> FakeChatClient:
        seen.append(options)
        return FakeChatClient("Una respuesta.")

    monkeypatch.setattr(evaluar, "build_client", fake_build_client)

    exit_code = evaluar.main(workspace.args(*flags))

    assert exit_code == 0
    assert seen == [{"dry_run": False, "use_cache": use_cache}]
    assert {row.respuesta for row in read_results(workspace.out)} == {"Una respuesta."}


def test_a_failing_model_is_recorded_and_the_run_finishes(
    evaluar: ModuleType,
    workspace: Workspace,
    monkeypatch: pytest.MonkeyPatch,
    capsys: pytest.CaptureFixture[str],
) -> None:
    monkeypatch.setattr(evaluar, "build_client", lambda settings, **options: FakeChatClient(""))

    exit_code = evaluar.main(workspace.args())

    assert exit_code == 0
    assert {row.respuesta for row in read_results(workspace.out)} == {"[ERROR: empty response]"}
    assert "10 failed" in capsys.readouterr().out


def test_grades_saved_while_the_models_answer_are_not_overwritten(
    evaluar: ModuleType, workspace: Workspace, monkeypatch: pytest.MonkeyPatch
) -> None:
    def grade_everything_then_answer(request: ChatRequest) -> str:
        rows = read_results(workspace.out)
        write_results(
            workspace.out, [row.model_copy(update={"correccion": Grade.CORRECT}) for row in rows]
        )
        return "Una respuesta."

    monkeypatch.setattr(
        evaluar, "build_client", lambda settings, **options: FakeChatClient("Una respuesta.")
    )
    evaluar.main(workspace.args())
    monkeypatch.setattr(
        evaluar,
        "build_client",
        lambda settings, **options: FakeChatClient(grade_everything_then_answer),
    )

    exit_code = evaluar.main(workspace.args())

    assert exit_code == 0
    assert {row.correccion for row in read_results(workspace.out)} == {Grade.CORRECT}


def test_the_results_file_keeps_the_required_header(
    evaluar: ModuleType, workspace: Workspace
) -> None:
    evaluar.main(workspace.args("--dry-run"))

    header = workspace.out.read_text(encoding="utf-8").splitlines()[0]
    assert header == ",".join(RESULT_COLUMNS)


def test_the_script_runs_from_the_command_line(workspace: Workspace) -> None:
    workspace.cases.write_text(",".join(CASE_COLUMNS) + "\n", encoding="utf-8")

    done = subprocess.run(
        [sys.executable, str(SCRIPT), *workspace.args("--dry-run")],
        capture_output=True,
        text=True,
        check=False,
        timeout=60,
    )

    assert done.returncode == 0
    assert "no test cases yet" in done.stdout
