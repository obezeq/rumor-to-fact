import hashlib
import json
from datetime import datetime
from pathlib import Path
from typing import Any

from rumor_to_fact.domain import ModelKind, ModelSpec, ResultRow, RunParams
from rumor_to_fact.evaluation.manifest import write_manifest
from rumor_to_fact.settings import EvaluationConfig, JudgeConfig

CONFIG = EvaluationConfig(
    system_prompt_file=Path("unused.txt"),
    params=RunParams(temperature=0.0, max_tokens=700, seed=7, repetitions=1),
    models=[
        ModelSpec(
            id="vendor/small", label="Small", kind=ModelKind.SMALL, vendor="Vendor", region="Europe"
        )
    ],
    judge=JudgeConfig(model="third/judge"),
)
ROWS = [
    ResultRow(id=1, modelo="vendor/small", tipo_modelo="small", respuesta="Bien.", ejecucion="r"),
    ResultRow(
        id=2,
        modelo="vendor/small",
        tipo_modelo="small",
        respuesta="[ERROR: empty response]",
        ejecucion="r",
    ),
]


def write(tmp_path: Path, **overrides: Any) -> dict[str, Any]:
    cases_file = tmp_path / "casos.csv"
    cases_file.write_bytes("id,entrada\n1,«hola»\n".encode())
    target = tmp_path / "data" / "runs" / "run-1.json"
    options: dict[str, Any] = {
        "run_id": "run-1",
        "config": CONFIG,
        "system_prompt": "Responde en español.",
        "cases_file": cases_file,
        "raw_log": tmp_path / "data" / "raw" / "run-1.jsonl",
        "rows": ROWS,
        "dry_run": False,
    }
    write_manifest(target, **{**options, **overrides})
    manifest: dict[str, Any] = json.loads(target.read_text(encoding="utf-8"))
    return manifest


def test_records_what_is_needed_to_reproduce_the_run(tmp_path: Path) -> None:
    manifest = write(tmp_path)

    assert manifest["run_id"] == "run-1"
    assert manifest["dry_run"] is False
    assert manifest["system_prompt"] == "Responde en español."
    assert manifest["system_prompt_sha256"] == (
        hashlib.sha256("Responde en español.".encode()).hexdigest()
    )
    assert manifest["params"] == {
        "temperature": 0.0,
        "max_tokens": 700,
        "seed": 7,
        "repetitions": 1,
        "reasoning_effort": None,
        "require_parameters": True,
    }
    assert manifest["models"] == [
        {
            "id": "vendor/small",
            "label": "Small",
            "kind": "small",
            "vendor": "Vendor",
            "region": "Europe",
        }
    ]
    assert datetime.fromisoformat(manifest["created_at"]).tzinfo is not None
    assert manifest["tool"].startswith("rumor-to-fact ")


def test_identifies_the_cases_file_by_name_and_hash(tmp_path: Path) -> None:
    manifest = write(tmp_path)

    assert manifest["cases"] == {
        "file": "casos.csv",
        "sha256": hashlib.sha256("id,entrada\n1,«hola»\n".encode()).hexdigest(),
        "count": 2,
    }


def test_counts_the_calls_and_the_failed_ones(tmp_path: Path) -> None:
    assert write(tmp_path)["calls"] == {"total": 2, "errors": 1}


def test_points_at_the_raw_log_without_absolute_paths(tmp_path: Path) -> None:
    text_before = write(tmp_path)

    assert text_before["raw_log"] == "run-1.jsonl"
    written = (tmp_path / "data" / "runs" / "run-1.json").read_text(encoding="utf-8")
    assert str(tmp_path) not in written


def test_marks_a_dry_run(tmp_path: Path) -> None:
    assert write(tmp_path, dry_run=True)["dry_run"] is True


def test_is_readable_utf8_ending_in_a_newline(tmp_path: Path) -> None:
    write(tmp_path, system_prompt="Texto con «comillas»")

    written = (tmp_path / "data" / "runs" / "run-1.json").read_text(encoding="utf-8")
    assert "Texto con «comillas»" in written
    assert written.endswith("}\n")
