import json
from pathlib import Path

import pytest

from rumor_to_fact.reporting.evidence import (
    EvidenceError,
    ModelUsage,
    RunSummary,
    render_index,
    render_run,
    summarize_runs,
    write_evidence,
)

FAKE_KEY = "sk-or-v1-0123456789abcdef"


@pytest.fixture
def data(tmp_path: Path) -> Path:
    (tmp_path / "runs").mkdir()
    (tmp_path / "raw").mkdir()
    return tmp_path


def write_manifest(data: Path, run_id: str, **fields: object) -> None:
    manifest = {
        "run_id": run_id,
        "started_at": "2026-12-21T01:00:00+00:00",
        "models": ["vendor/large", "other/small"],
        "params": {"temperature": 0.0, "max_tokens": 700, "seed": 7, "repetitions": 1},
        **fields,
    }
    (data / "runs" / f"{run_id}.json").write_text(json.dumps(manifest), encoding="utf-8")


def write_raw(data: Path, run_id: str, records: list[dict[str, object]]) -> None:
    lines = "".join(f"{json.dumps(record, ensure_ascii=False)}\n" for record in records)
    (data / "raw" / f"{run_id}.jsonl").write_text(lines, encoding="utf-8")


def call(model: str, **fields: object) -> dict[str, object]:
    return {
        "model": model,
        "prompt_tokens": 100,
        "completion_tokens": 50,
        "cost_usd": 0.001,
        "cached": False,
        "error": None,
        **fields,
    }


def summarize(data: Path) -> list[RunSummary]:
    return summarize_runs(data / "runs", data / "raw")


def test_no_data_directories_mean_no_runs(tmp_path: Path) -> None:
    assert summarize_runs(tmp_path / "runs", tmp_path / "raw") == []


def test_a_run_is_summarised_from_its_manifest_and_its_raw_log(data: Path) -> None:
    write_manifest(data, "run-1")
    write_raw(
        data,
        "run-1",
        [call("vendor/large"), call("vendor/large", cached=True), call("other/small")],
    )

    (run,) = summarize(data)

    assert run.run_id == "run-1"
    assert run.date == "2026-12-21T01:00:00+00:00"
    assert run.models == ("vendor/large", "other/small")
    assert run.parameters == {
        "temperature": "0.0",
        "max_tokens": "700",
        "seed": "7",
        "repetitions": "1",
    }
    assert run.usage == (
        ModelUsage(
            model="vendor/large",
            calls=2,
            errors=0,
            cached=1,
            prompt_tokens=100,
            completion_tokens=50,
            cost_usd=pytest.approx(0.001),
        ),
        ModelUsage(
            model="other/small",
            calls=1,
            errors=0,
            cached=0,
            prompt_tokens=100,
            completion_tokens=50,
            cost_usd=pytest.approx(0.001),
        ),
    )
    assert (run.calls, run.errors, run.cached) == (3, 0, 1)
    assert (run.prompt_tokens, run.completion_tokens) == (200, 100)
    assert run.cost_usd == pytest.approx(0.002)


def test_a_run_served_from_the_cache_reports_no_tokens_and_no_cost(data: Path) -> None:
    write_manifest(data, "run-2")
    write_raw(data, "run-2", [call("vendor/large", cached=True) for _ in range(10)])

    (run,) = summarize(data)

    assert (run.calls, run.cached) == (10, 10)
    assert (run.prompt_tokens, run.completion_tokens, run.cost_usd) == (0, 0, None)


def test_a_judge_run_is_summarised_like_any_other_run(data: Path) -> None:
    manifest = {
        "run_id": "run-3",
        "kind": "judge",
        "created_at": "2026-12-21T02:00:00+00:00",
        "models": ["third/judge"],
        "params": {"prompt_version": "v2", "temperature": 0.0, "max_tokens": 500},
    }
    (data / "runs" / "judge-run-3.json").write_text(json.dumps(manifest), encoding="utf-8")
    write_raw(data, "judge-run-3", [call("third/judge", answer_model="vendor/large")])

    (run,) = summarize(data)

    assert run.run_id == "judge-run-3"
    assert run.models == ("third/judge",)
    assert run.parameters["prompt_version"] == "v2"
    assert [usage.model for usage in run.usage] == ["third/judge"]


def test_usage_fields_are_found_when_the_record_nests_them(data: Path) -> None:
    write_raw(
        data,
        "run-1",
        [
            {
                "case_id": 1,
                "request": {"model": "vendor/large", "max_tokens": 700},
                "result": {
                    "text": "respuesta",
                    "raw": {"usage": {"prompt_tokens": 12, "completion_tokens": 34, "cost": 0.5}},
                },
            }
        ],
    )

    (run,) = summarize(data)

    assert run.usage == (
        ModelUsage(
            model="vendor/large",
            calls=1,
            errors=0,
            cached=0,
            prompt_tokens=12,
            completion_tokens=34,
            cost_usd=0.5,
        ),
    )


def test_the_layout_written_by_the_runner_is_understood(data: Path) -> None:
    model = {
        "id": "vendor/large",
        "label": "Large",
        "kind": "large_commercial",
        "vendor": "Vendor",
        "region": "USA",
    }
    manifest = {
        "run_id": "run-1",
        "created_at": "2026-12-21T02:00:00+00:00",
        "dry_run": False,
        "system_prompt": "Responde en español.",
        "params": {"temperature": 0.0, "max_tokens": 700, "seed": 7, "repetitions": 1},
        "models": [model],
        "cases": {"file": "casos.csv", "sha256": "0" * 64, "count": 2},
        "calls": {"total": 2, "errors": 1},
        "raw_log": "run-1.jsonl",
    }
    (data / "runs" / "run-1.json").write_text(json.dumps(manifest), encoding="utf-8")
    (data / "runs" / "run-1.resultados-before.csv").write_text("id\n", encoding="utf-8")
    request = {"model": "vendor/large", "temperature": 0.0, "max_tokens": 700, "seed": 7}
    answered = {
        "run_id": "run-1",
        "timestamp": "2026-12-21T02:00:01+00:00",
        "model": "vendor/large",
        "case_id": 1,
        "repetition": 1,
        "request": request,
        "response_text": "respuesta",
        "error": None,
        "served_model": "vendor/large-20261201",
        "provider": "Provider",
        "usage": {"prompt_tokens": 11, "completion_tokens": 22, "cost_usd": 0.003},
        "latency_ms": 900,
        "cached": False,
        "response": {"usage": {"prompt_tokens": 999, "completion_tokens": 999}},
    }
    failed = {
        "run_id": "run-1",
        "timestamp": "2026-12-21T02:00:02+00:00",
        "model": "vendor/large",
        "case_id": 2,
        "repetition": 1,
        "request": request,
        "response_text": None,
        "error": "HTTP 500 after 4 attempts",
    }
    write_raw(data, "run-1", [answered, failed])

    (run,) = summarize(data)

    assert run.date == "2026-12-21T02:00:00+00:00"
    assert run.models == ("vendor/large",)
    assert run.parameters["max_tokens"] == "700"
    assert run.usage == (
        ModelUsage(
            model="vendor/large",
            calls=2,
            errors=1,
            cached=0,
            prompt_tokens=11,
            completion_tokens=22,
            cost_usd=0.003,
        ),
    )


def test_the_shallowest_field_wins_over_a_nested_one(data: Path) -> None:
    record = call("vendor/large", prompt_tokens=7, raw={"usage": {"prompt_tokens": 999}})
    write_raw(data, "run-1", [record])

    (run,) = summarize(data)

    assert run.prompt_tokens == 7


def test_failed_calls_are_counted_as_errors(data: Path) -> None:
    write_raw(
        data,
        "run-1",
        [
            call("vendor/large"),
            {"model": "vendor/large", "error": "HTTP 500 after 4 attempts"},
        ],
    )

    (run,) = summarize(data)

    assert (run.calls, run.errors) == (2, 1)
    assert run.prompt_tokens == 100


def test_the_cost_is_unknown_when_no_call_reports_one(data: Path) -> None:
    write_raw(data, "run-1", [{"model": "vendor/large", "prompt_tokens": 5}])

    (run,) = summarize(data)

    assert run.cost_usd is None
    assert run.usage[0].cost_usd is None


def test_a_raw_log_without_a_manifest_is_still_summarised(data: Path) -> None:
    write_raw(data, "run-9", [call("vendor/large"), call("other/small")])

    (run,) = summarize(data)

    assert run.run_id == "run-9"
    assert run.date is None
    assert run.models == ("vendor/large", "other/small")
    assert run.parameters == {}


def test_a_manifest_without_a_raw_log_has_no_calls(data: Path) -> None:
    write_manifest(data, "run-1")

    (run,) = summarize(data)

    assert run.usage == ()
    assert (run.calls, run.prompt_tokens, run.cost_usd) == (0, 0, None)


def test_models_declared_as_objects_are_listed_by_id(data: Path) -> None:
    write_manifest(data, "run-1", models=[{"id": "vendor/large", "label": "Large"}])

    (run,) = summarize(data)

    assert run.models == ("vendor/large",)


def test_runs_are_ordered_by_run_id(data: Path) -> None:
    write_manifest(data, "20261221-b")
    write_raw(data, "20261220-a", [call("vendor/large")])

    assert [run.run_id for run in summarize(data)] == ["20261220-a", "20261221-b"]


def test_a_record_without_a_model_is_counted_as_unknown(data: Path) -> None:
    write_raw(data, "run-1", [{"prompt_tokens": 3}])

    (run,) = summarize(data)

    assert run.usage[0].model == "unknown"


def test_blank_lines_in_a_raw_log_are_skipped(data: Path) -> None:
    line = json.dumps(call("vendor/large"))
    (data / "raw" / "run-1.jsonl").write_text(f"{line}\n\n{line}\n", encoding="utf-8")

    (run,) = summarize(data)

    assert run.calls == 2


def test_a_manifest_that_is_not_json_fails_loudly(data: Path) -> None:
    (data / "runs" / "run-1.json").write_text("{not json", encoding="utf-8")

    with pytest.raises(EvidenceError, match=r"run-1\.json"):
        summarize(data)


def test_a_manifest_that_is_not_an_object_fails_loudly(data: Path) -> None:
    (data / "runs" / "run-1.json").write_text("[1, 2]", encoding="utf-8")

    with pytest.raises(EvidenceError, match="JSON object"):
        summarize(data)


def test_a_broken_raw_line_fails_loudly_with_its_line_number(data: Path) -> None:
    line = json.dumps(call("vendor/large"))
    (data / "raw" / "run-1.jsonl").write_text(f"{line}\n{{broken\n", encoding="utf-8")

    with pytest.raises(EvidenceError, match=r"run-1\.jsonl, line 2"):
        summarize(data)


def test_a_raw_line_that_is_not_an_object_fails_loudly(data: Path) -> None:
    (data / "raw" / "run-1.jsonl").write_text("[1, 2]\n", encoding="utf-8")

    with pytest.raises(EvidenceError, match=r"line 1: the record must be a JSON object"):
        summarize(data)


def test_secrets_never_reach_the_summaries(data: Path) -> None:
    write_manifest(
        data,
        "run-1",
        started_at=f"2026-12-21 {FAKE_KEY}",
        models=[f"vendor/{FAKE_KEY}"],
        params={"temperature": 0.0, "api_key": "plain-secret", "note": f"used {FAKE_KEY}"},
        headers={"Authorization": f"Bearer {FAKE_KEY}"},
    )
    write_raw(data, "run-1", [call(f"model-{FAKE_KEY}", authorization=f"Bearer {FAKE_KEY}")])

    summaries = summarize(data)
    rendered = render_index(summaries) + render_run(summaries[0])

    assert FAKE_KEY not in rendered
    assert "plain-secret" not in rendered
    assert "api_key" not in rendered
    assert "[REDACTED]" in rendered
    assert "temperature=0.0" in rendered


def test_render_run_shows_the_totals_and_the_usage_per_model(data: Path) -> None:
    write_manifest(data, "run-1")
    write_raw(
        data,
        "run-1",
        [
            call("vendor/large", prompt_tokens=1200, cached=True),
            call("other/small"),
            {"model": "other/small", "error": "HTTP 500"},
        ],
    )

    (run,) = summarize(data)

    assert render_run(run) == (
        "<!-- Generated by `rtf evidence` from data/runs and data/raw. Do not edit by hand. -->\n"
        "\n"
        "# Run `run-1`\n"
        "\n"
        "- Date: 2026-12-21T01:00:00+00:00\n"
        "- Models: `vendor/large`, `other/small`\n"
        "- Parameters: temperature=0.0, max_tokens=700, seed=7, repetitions=1\n"
        "- Calls: 3 (1 failed, 1 served from the cache)\n"
        "- Tokens: 100 prompt, 50 completion (calls served from the cache are not counted)\n"
        "- Cost: 0.0010 USD\n"
        "\n"
        "| Model | Calls | Failed | Cached | Prompt tokens | Completion tokens | Cost (USD) |\n"
        "| --- | --- | --- | --- | --- | --- | --- |\n"
        "| `vendor/large` | 1 | 0 | 1 | 0 | 0 | n/a |\n"
        "| `other/small` | 2 | 1 | 0 | 100 | 50 | 0.0010 |\n"
    )


def test_render_run_marks_what_is_unknown(data: Path) -> None:
    write_raw(data, "run-1", [{"model": "vendor/large"}])

    (run,) = summarize(data)
    rendered = render_run(run)

    assert "- Date: unknown (no manifest)" in rendered
    assert "- Parameters: unknown (no manifest)" in rendered
    assert "- Cost: n/a" in rendered


def test_render_index_links_every_run(data: Path) -> None:
    write_manifest(data, "run-1")
    write_raw(data, "run-1", [call("vendor/large")])
    write_raw(data, "run-2", [call("other/small")])

    index = render_index(summarize(data))

    assert index.startswith("<!-- Generated by `rtf evidence`")
    assert "# Run evidence" in index
    assert (
        "| [run-1](run-1.md) | 2026-12-21T01:00:00+00:00 | 2 | 1 | 0 | 100 | 50 | 0.0010 |" in index
    )
    assert "| [run-2](run-2.md) | unknown | 1 | 1 | 0 | 100 | 50 | 0.0010 |" in index


def test_write_evidence_writes_one_file_per_run_and_an_index(data: Path) -> None:
    write_manifest(data, "run-1")
    write_raw(data, "run-1", [call("vendor/large")])
    out = data / "docs" / "evidence"

    written = write_evidence(data / "runs", data / "raw", out)

    assert written == [out / "run-1.md", out / "runs.md"]
    assert (out / "run-1.md").read_text(encoding="utf-8").startswith("<!-- Generated")
    assert "[run-1](run-1.md)" in (out / "runs.md").read_text(encoding="utf-8")


def test_write_evidence_leaves_the_folder_readme_alone(data: Path) -> None:
    write_manifest(data, "run-1")
    write_raw(data, "run-1", [call("vendor/large")])
    out = data / "docs" / "evidence"
    out.mkdir(parents=True)
    (out / "README.md").write_text("# Evidence\n\nWritten by hand.\n", encoding="utf-8")

    write_evidence(data / "runs", data / "raw", out)

    assert (out / "README.md").read_text(encoding="utf-8") == "# Evidence\n\nWritten by hand.\n"


def test_write_evidence_is_deterministic(data: Path) -> None:
    write_manifest(data, "run-1")
    write_raw(data, "run-1", [call("vendor/large")])
    out = data / "docs" / "evidence"

    write_evidence(data / "runs", data / "raw", out)
    first = {path.name: path.read_bytes() for path in out.iterdir()}
    write_evidence(data / "runs", data / "raw", out)

    assert {path.name: path.read_bytes() for path in out.iterdir()} == first


def test_write_evidence_writes_nothing_without_runs(data: Path) -> None:
    out = data / "docs" / "evidence"

    assert write_evidence(data / "runs", data / "raw", out) == []
    assert not out.exists()
