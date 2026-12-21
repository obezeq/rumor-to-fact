# Evidence

This folder holds two kinds of files.

The evidence summaries that `uv run rtf evidence` derives from the runs: one page per run,
named after the run id, and an index of every run in [`runs.md`](runs.md). They are
generated files: do not edit them by hand.

The reports of the live smoke run of 2026-12-21 and of the quality gates. The command never
touches them or this page:

| File | Content |
|---|---|
| [`live-smoke-run.md`](live-smoke-run.md) | The run of the demo fixtures against the real OpenRouter API: commands, models, calls, tokens, cost, latency and the cache check |
| [`judge-ab-demo.md`](judge-ab-demo.md) | Judge prompt v1 and v2 compared with each other on the demo answers |
| [`live-smoke-http-attempts.log`](live-smoke-http-attempts.log) | One line per HTTP request of the smoke run |
| [`test-report.md`](test-report.md) | The test suite: number of tests and coverage table |
| [`quality-gates.md`](quality-gates.md) | The output of ruff, the format check and mypy |

Every run recorded so far is part of that smoke run. It used the AI-written demo fixtures in
`examples/demo/`, so no page here describes a result of the project yet. The manifest of a
run names the file it read or wrote: `casos_demo.csv` and `resultados_demo.csv`,
`judge_v1.csv` or `judge_v2.csv` for the smoke run, `casos.csv` and `resultados.csv` for a
run on the author's cases.

## Where each kind of evidence lives

| Evidence | Location | Written by |
|---|---|---|
| Raw API exchanges, one JSON line per call, credentials scrubbed | `data/raw/` | `rtf run` (`<run id>.jsonl`), `rtf judge` (`judge-<run id>.jsonl`) |
| Run manifests, one JSON file per run | `data/runs/` | `rtf run`, `rtf judge` |
| Answers, human grades and judge grades | `resultados.csv` | `rtf run`, `rtf grade`, `rtf judge` |
| Tables in the project document | The `AUTO` blocks of `README.md` | `rtf report` |
| Evidence summaries | This folder | `rtf evidence` |

## How to trace a number back to its source

Every figure in the README tables is computed from `resultados.csv`. Every row of
`resultados.csv` carries the id of the run that produced it in the column `ejecucion`, and
the raw responses of that run are in `data/raw/`. A percentage can therefore be followed back
to the rows it counts, and each row to the response the model actually returned. The judge
columns are traced through the judge logs: each record names the case, the model that wrote
the answer and the repetition, and holds the judge's full reply.

Any run on the fixtures in `examples/demo/` is a test of the tooling. Its output is not a
result of the project and is never reported as one.
