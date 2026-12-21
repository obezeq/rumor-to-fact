import json
from pathlib import Path
from typing import Any

import pytest

from rumor_to_fact.redaction import REDACTED
from rumor_to_fact.storage.raw_log import RawLog


def read_records(path: Path) -> list[dict[str, Any]]:
    with path.open(encoding="utf-8", newline="\n") as handle:
        return [json.loads(line) for line in handle]


def test_appends_one_json_object_per_line(tmp_path: Path) -> None:
    path = tmp_path / "run.jsonl"
    log = RawLog(path)

    log.append({"case": 1, "text": "uno"})
    log.append({"case": 2, "text": "dos"})

    assert path.read_text(encoding="utf-8").count("\n") == 2
    assert read_records(path) == [{"case": 1, "text": "uno"}, {"case": 2, "text": "dos"}]


def test_creates_missing_parent_directories(tmp_path: Path) -> None:
    path = tmp_path / "data" / "raw" / "run.jsonl"

    RawLog(path).append({"ok": True})

    assert read_records(path) == [{"ok": True}]


def test_never_overwrites_what_is_already_logged(tmp_path: Path) -> None:
    path = tmp_path / "run.jsonl"
    RawLog(path).append({"n": 1})

    RawLog(path).append({"n": 2})

    assert read_records(path) == [{"n": 1}, {"n": 2}]


def test_keeps_spanish_text_readable_and_every_record_on_one_line(tmp_path: Path) -> None:
    path = tmp_path / "run.jsonl"
    text = "«Canción añeja», dijo el niño.\nSegunda línea\u2028tercera"

    RawLog(path).append({"text": text})

    raw = path.read_text(encoding="utf-8")
    assert "«Canción añeja», dijo el niño." in raw
    assert len(raw.splitlines()) == 1
    assert read_records(path) == [{"text": text}]


@pytest.mark.parametrize(
    "key",
    ["Authorization", "authorization", "api_key", "OPENROUTER_API_KEY", "x-api-key"],
)
def test_redacts_credential_fields_at_any_depth(tmp_path: Path, key: str) -> None:
    path = tmp_path / "run.jsonl"

    RawLog(path).append({"request": {"headers": [{key: "hunter2-value"}]}})

    assert "hunter2-value" not in path.read_text(encoding="utf-8")
    assert read_records(path) == [{"request": {"headers": [{key: REDACTED}]}}]


def test_redacts_key_shaped_text_wherever_it_appears(tmp_path: Path) -> None:
    path = tmp_path / "run.jsonl"
    fake_key = "sk-or-v1-" + "0" * 16

    RawLog(path).append(
        {"error": f"401 for Bearer {fake_key} (bad key)", "items": [f"key={fake_key}."]}
    )

    raw = path.read_text(encoding="utf-8")
    assert fake_key not in raw
    assert read_records(path) == [
        {"error": f"401 for Bearer {REDACTED} (bad key)", "items": [f"key={REDACTED}."]}
    ]


def test_does_not_modify_the_record_it_is_given(tmp_path: Path) -> None:
    record = {"headers": {"Authorization": "hunter2-value"}}

    RawLog(tmp_path / "run.jsonl").append(record)

    assert record == {"headers": {"Authorization": "hunter2-value"}}


def test_rejects_values_that_are_not_json(tmp_path: Path) -> None:
    path = tmp_path / "run.jsonl"

    with pytest.raises(TypeError):
        RawLog(path).append({"path": tmp_path})

    assert not path.exists() or path.read_text(encoding="utf-8") == ""
