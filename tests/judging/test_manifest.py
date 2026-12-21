import hashlib
import json
from pathlib import Path

import pytest

from rumor_to_fact.domain import Grade, ResultRow
from rumor_to_fact.judging.manifest import (
    JudgeCounts,
    MixedJudgeError,
    check_same_judge,
    judge_run_name,
    write_judge_manifest,
)
from rumor_to_fact.judging.prompts import load_judge_instructions
from rumor_to_fact.settings import JudgeConfig

JUDGE = JudgeConfig(model="judge-vendor/judge-model", prompt_version="v1")
RESULTS = Path("somewhere") / "resultados.csv"


def write(runs: Path, run_id: str, judge: JudgeConfig = JUDGE, results: Path = RESULTS) -> Path:
    path = runs / f"{judge_run_name(run_id)}.json"
    write_judge_manifest(
        path,
        run_id=run_id,
        judge=judge,
        results_file=results,
        raw_log=runs.parent / "raw" / f"{judge_run_name(run_id)}.jsonl",
        counts=JudgeCounts(sent=3, graded=2, unparsed=1, failed=0),
        only_missing=True,
    )
    return path


def judged_row() -> ResultRow:
    return ResultRow(
        id=1, modelo="m", tipo_modelo="small", respuesta="x", correccion_juez=Grade.CORRECT
    )


def test_a_judge_run_is_named_apart_from_the_evaluation_runs() -> None:
    assert judge_run_name("20261221T070509Z-ab12") == "judge-20261221T070509Z-ab12"


def test_the_manifest_says_who_judged_with_which_prompt(tmp_path: Path) -> None:
    manifest = json.loads(write(tmp_path / "runs", "run-1").read_text(encoding="utf-8"))

    instructions = load_judge_instructions("v1")
    assert manifest["run_id"] == "run-1"
    assert manifest["kind"] == "judge"
    assert manifest["models"] == ["judge-vendor/judge-model"]
    assert manifest["params"] == {"prompt_version": "v1", "temperature": 0.0, "max_tokens": 500}
    assert manifest["prompt_sha256"] == hashlib.sha256(instructions.encode()).hexdigest()
    assert manifest["results_file"] == "resultados.csv"
    assert manifest["raw_log"] == "judge-run-1.jsonl"
    assert manifest["answers"] == {"sent": 3, "graded": 2, "unparsed": 1, "failed": 0}
    assert manifest["only_missing"] is True
    assert str(tmp_path) not in json.dumps(manifest)


def test_the_same_judge_and_prompt_can_fill_the_missing_grades(tmp_path: Path) -> None:
    write(tmp_path, "run-1")

    check_same_judge([judged_row()], JUDGE, tmp_path, RESULTS)


@pytest.mark.parametrize(
    "other",
    [
        JUDGE.model_copy(update={"prompt_version": "v2"}),
        JUDGE.model_copy(update={"model": "other-vendor/other-judge"}),
    ],
)
def test_another_judge_or_prompt_cannot_fill_the_missing_grades(
    tmp_path: Path, other: JudgeConfig
) -> None:
    write(tmp_path, "run-1")

    with pytest.raises(MixedJudgeError, match="--all"):
        check_same_judge([judged_row()], other, tmp_path, RESULTS)


def test_the_latest_manifest_of_the_same_results_file_is_the_one_compared(tmp_path: Path) -> None:
    v2 = JUDGE.model_copy(update={"prompt_version": "v2"})
    write(tmp_path, "run-1")
    write(tmp_path, "run-2", v2)
    write(tmp_path, "run-3", JUDGE, results=Path("variants") / "resultados_v1.csv")

    check_same_judge([judged_row()], v2, tmp_path, RESULTS)
    with pytest.raises(MixedJudgeError):
        check_same_judge([judged_row()], JUDGE, tmp_path, RESULTS)


def test_nothing_is_compared_without_judge_grades_or_without_a_manifest(tmp_path: Path) -> None:
    ungraded = judged_row().model_copy(update={"correccion_juez": None})
    v2 = JUDGE.model_copy(update={"prompt_version": "v2"})

    check_same_judge([judged_row()], v2, tmp_path / "missing", RESULTS)
    write(tmp_path, "run-1")
    check_same_judge([ungraded], v2, tmp_path, RESULTS)


def test_a_manifest_that_cannot_be_read_is_ignored(tmp_path: Path) -> None:
    (tmp_path / "judge-run-0.json").write_text("not json", encoding="utf-8")
    v2 = JUDGE.model_copy(update={"prompt_version": "v2"})

    check_same_judge([judged_row()], v2, tmp_path, RESULTS)
