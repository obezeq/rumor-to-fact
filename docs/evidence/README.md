# Evidence

This folder holds the evidence summaries that `uv run rtf evidence` derives from the runs:
one page per run, named after the run id, and an index of every run in `runs.md`. They are
generated files: do not edit them by hand. This page is the only hand-written file here, and
the command never touches it.

Nothing has been generated yet. The folder fills up after the first evaluation run on the
author's cases.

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
