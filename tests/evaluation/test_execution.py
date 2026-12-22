"""The run use case end to end, with an in-memory client and temporary files."""

import json
from pathlib import Path

import pytest

from rumor_to_fact.domain import (
    CASE_COLUMNS,
    DRY_RUN_PREFIX,
    Grade,
    ModelKind,
    ModelSpec,
    ResultRow,
    RunParams,
)
from rumor_to_fact.evaluation.execution import (
    CHECKPOINT_EVERY,
    DryRunRefusedError,
    execute_run,
)
from rumor_to_fact.evaluation.paths import RunPaths
from rumor_to_fact.llm.base import ChatClient, ChatRequest
from rumor_to_fact.llm.fake import FakeChatClient
from rumor_to_fact.settings import EvaluationConfig, JudgeConfig
from rumor_to_fact.storage.cases import CasesFileError
from rumor_to_fact.storage.results import read_results, write_results

MODEL = ModelSpec(
    id="vendor/small", label="Small", kind=ModelKind.SMALL, vendor="Vendor", region="Europe"
)
CASE_COUNT = CHECKPOINT_EVERY + 2


class Workspace:
    """Temporary cases, config and output paths for one run."""

    def __init__(self, root: Path, cases: int = CASE_COUNT) -> None:
        self.cases_file = root / "casos.csv"
        lines = [",".join(CASE_COLUMNS)]
        lines += [
            f"{number},entrada {number},esperada,criterio,prueba" for number in range(1, cases + 1)
        ]
        self.cases_file.write_text("\n".join(lines) + "\n", encoding="utf-8")
        prompt = root / "system.txt"
        prompt.write_text("Responde en español.\n", encoding="utf-8")
        self.paths = RunPaths(results=root / "resultados.csv", data_dir=root / "data")
        self.config = EvaluationConfig(
            system_prompt_file=prompt,
            params=RunParams(),
            models=[MODEL],
            judge=JudgeConfig(model="third/judge"),
        )

    def run(self, client: ChatClient, *, dry_run: bool = False, replace_graded: bool = False):  # type: ignore[no-untyped-def]
        return execute_run(
            self.cases_file,
            self.paths,
            self.config,
            lambda: client,
            dry_run=dry_run,
            replace_graded=replace_graded,
        )

    def stored(self) -> list[ResultRow]:
        return read_results(self.paths.results)

    def backups(self) -> list[Path]:
        return sorted((self.paths.data_dir / "runs").glob("*.resultados-before.csv"))


@pytest.fixture
def workspace(tmp_path: Path) -> Workspace:
    return Workspace(tmp_path)


def stored_row(case: int, respuesta: str, **grades: object) -> ResultRow:
    return ResultRow(
        id=case,
        modelo=MODEL.id,
        tipo_modelo="small",
        respuesta=respuesta,
        ejecucion="older-run",
        **grades,  # type: ignore[arg-type]
    )


def test_a_run_writes_the_results_the_raw_log_and_the_manifest(workspace: Workspace) -> None:
    report = workspace.run(FakeChatClient("Una respuesta."))

    assert report is not None
    assert workspace.stored() == report.fresh == report.outcome.rows
    assert len(report.fresh) == CASE_COUNT
    raw_log = workspace.paths.raw_log(report.run_id)
    assert len(raw_log.read_text(encoding="utf-8").splitlines()) == CASE_COUNT
    manifest = json.loads(workspace.paths.manifest(report.run_id).read_text(encoding="utf-8"))
    assert manifest["calls"] == {"total": CASE_COUNT, "errors": 0}


def test_without_cases_nothing_is_built_or_written(tmp_path: Path) -> None:
    workspace = Workspace(tmp_path, cases=0)

    def no_client() -> ChatClient:
        raise AssertionError("no client is needed without cases")

    report = execute_run(
        workspace.cases_file, workspace.paths, workspace.config, no_client, dry_run=False
    )

    assert report is None
    assert not workspace.paths.results.exists()
    assert not workspace.paths.data_dir.exists()


def test_a_repeated_case_id_stops_the_run_before_any_call(workspace: Workspace) -> None:
    with workspace.cases_file.open("a", encoding="utf-8") as handle:
        handle.write("2,otra entrada,esperada,criterio,prueba\n")

    def no_client() -> ChatClient:
        raise AssertionError("no client is needed when the cases are refused")

    with pytest.raises(CasesFileError, match="more than once: 2"):
        execute_run(
            workspace.cases_file, workspace.paths, workspace.config, no_client, dry_run=False
        )

    assert not workspace.paths.results.exists()


def test_the_results_are_saved_while_the_run_is_in_progress(workspace: Workspace) -> None:
    seen: list[int] = []

    def reply(request: ChatRequest) -> str:
        seen.append(len(workspace.stored()))
        return "Una respuesta."

    workspace.run(FakeChatClient(reply))

    assert seen[CHECKPOINT_EVERY - 1] == 0
    assert seen[CHECKPOINT_EVERY] == CHECKPOINT_EVERY
    assert len(workspace.stored()) == CASE_COUNT


def test_an_interrupted_run_keeps_the_answers_it_obtained(workspace: Workspace) -> None:
    def reply(request: ChatRequest) -> str:
        if request.messages[-1].content == "entrada 4":
            raise KeyboardInterrupt
        return "Una respuesta."

    with pytest.raises(KeyboardInterrupt):
        workspace.run(FakeChatClient(reply))

    assert [row.id for row in workspace.stored()] == [1, 2, 3]


def test_a_dry_run_refuses_a_results_file_with_real_answers(workspace: Workspace) -> None:
    write_results(
        workspace.paths.results, [stored_row(1, "Una respuesta.", correccion=Grade.CORRECT)]
    )
    before = workspace.paths.results.read_bytes()

    with pytest.raises(DryRunRefusedError, match="real answers"):
        workspace.run(FakeChatClient("unused"), dry_run=True)

    assert workspace.paths.results.read_bytes() == before
    assert not workspace.paths.data_dir.exists()


def test_a_dry_run_can_be_repeated_over_its_own_placeholders(workspace: Workspace) -> None:
    placeholder = FakeChatClient(f"{DRY_RUN_PREFIX} nothing was sent")
    workspace.run(placeholder, dry_run=True)

    report = workspace.run(placeholder, dry_run=True)

    assert report is not None
    assert {row.ejecucion for row in workspace.stored()} == {report.run_id}


def test_a_graded_row_keeps_its_answer_and_no_backup_is_needed(workspace: Workspace) -> None:
    graded = stored_row(1, "La respuesta corregida.", correccion=Grade.CORRECT)
    write_results(workspace.paths.results, [graded])

    report = workspace.run(FakeChatClient("Otra respuesta."))

    assert report is not None
    assert workspace.stored()[0] == graded
    assert report.outcome.kept_graded == 1
    assert workspace.backups() == []


def test_replacing_graded_rows_backs_the_previous_file_up_first(workspace: Workspace) -> None:
    write_results(
        workspace.paths.results,
        [stored_row(1, "La respuesta corregida.", correccion=Grade.CORRECT)],
    )
    before = workspace.paths.results.read_bytes()

    report = workspace.run(FakeChatClient("Otra respuesta."), replace_graded=True)

    assert report is not None
    assert workspace.backups() == [workspace.paths.backup(report.run_id)]
    assert workspace.backups()[0].read_bytes() == before
    assert workspace.stored()[0].correccion is None
    assert report.outcome.cleared_grades == 1


def test_losing_a_judge_grade_backs_the_previous_file_up_too(workspace: Workspace) -> None:
    write_results(
        workspace.paths.results,
        [stored_row(1, "La respuesta juzgada.", correccion_juez=Grade.PARTIAL)],
    )
    before = workspace.paths.results.read_bytes()

    report = workspace.run(FakeChatClient("Otra respuesta."))

    assert report is not None
    assert report.outcome.cleared_judge_grades == 1
    assert workspace.backups()[0].read_bytes() == before
