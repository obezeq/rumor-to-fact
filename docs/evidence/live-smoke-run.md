# Live smoke run on the demo fixtures

> [!IMPORTANT]
> The cases behind every number on this page are the **AI-written demo fixtures** in
> [`examples/demo/casos_demo.csv`](../../examples/demo/casos_demo.csv): five toy tasks such
> as naming a colour or continuing a number series. They say nothing about the real dataset,
> about the phenomenon the project studies or about how good any model is. The run only
> shows that the tooling works end to end against the real OpenRouter API. The root
> `casos.csv` and `resultados.csv` were not read as input and were not written: they still
> hold only their header row.

- Date: 2026-12-21, from 01:03 to 01:06 UTC.
- Branch: `test/live-smoke`.
- Tool: rumor-to-fact 0.1.0, configuration `config/evaluation.toml` as committed (no change
  was needed: every model id and every parameter was accepted).
- Human grades: none. Nobody graded these answers by hand; the columns `correccion` and
  `justificacion` are empty in every file the run wrote.

## Totals

| | Value | Limit set for the run |
|---|---|---|
| Chat-completion requests sent to the API | 51 | 150 |
| Requests that were retried | 0 | |
| Requests that failed | 0 | |
| Total cost reported by the API | 0.125499 USD | |
| Most expensive single request | 0.005877 USD (a judge request, prompt v2) | 0.20 USD |

The 51 requests are 25 model answers, 13 judge requests with prompt v1 and 13 with prompt
v2. One more request went to OpenRouter before the run: a `GET /api/v1/models` without the
key, to check the configured model ids and their prices against the public catalogue. It
costs nothing.

## Commands

Run from the repository root, in this order.

```bash
# 1. The evaluation: 5 cases x 5 models.
uv run python evaluar.py --cases examples/demo/casos_demo.csv --out examples/demo/resultados_demo.csv

# 2. The judge, once per prompt variant, each into its own file.
uv run rtf judge --cases examples/demo/casos_demo.csv --results examples/demo/resultados_demo.csv --prompt-version v1 --out examples/demo/judge_v1.csv
uv run rtf judge --cases examples/demo/casos_demo.csv --results examples/demo/resultados_demo.csv --prompt-version v2 --out examples/demo/judge_v2.csv

# 3. The judge with the configured prompt version (v2), into the results file.
uv run rtf judge --cases examples/demo/casos_demo.csv --results examples/demo/resultados_demo.csv

# 4. The evaluation again, to check the cache and the merge.
uv run python evaluar.py --cases examples/demo/casos_demo.csv --out examples/demo/resultados_demo.csv

# 5. The judge again: nothing is left to judge.
uv run rtf judge --cases examples/demo/casos_demo.csv --results examples/demo/resultados_demo.csv

# 6. The evidence pages.
uv run rtf evidence
```

Each command that could reach the API was started through a small guard script kept outside
the repository. The guard wraps `httpx.Client.send` and changes nothing else: it appends
one line per HTTP request to a log (time, method, host and path, status, reported cost;
never a header), refuses to send once 150 requests are logged, and stops the process if a
response reports a cost above 0.20 USD. Neither limit was reached. Its log is
[`live-smoke-http-attempts.log`](live-smoke-http-attempts.log) (local time, UTC+1); it is
what shows that no request was retried, which the raw logs alone cannot show because they
hold one record per call, not per attempt.

## Evaluated models (run `20261221T010307Z-5cee`)

The same system prompt and the same parameters went to every model: temperature 0.0,
max_tokens 700, seed 7, one repetition, `require_parameters = true`, no reasoning setting.
"Served model" and "Provider" are the `model` and `provider` fields of the API responses;
the number in brackets is the number of calls that provider served. Every call ended with
the finish reason `stop`. Latency is the time of the HTTP request in milliseconds.

| Requested id | Kind | Served model | Provider | Calls | Failed | Prompt tokens | Completion tokens | Cost (USD) | Latency mean / min / max |
|---|---|---|---|---|---|---|---|---|---|
| `google/gemini-4-neon` | large_commercial | `google/gemini-4-neon` | Google (5) | 5 | 0 | 428 | 790 | 0.013003 | 3026 / 2620 / 3418 |
| `mistralai/mistral-large-4-0` | open_weights | `mistralai/mistral-large-4-0` | Mistral (5) | 5 | 0 | 325 | 476 | 0.001215 | 1411 / 919 / 1943 |
| `qwen/qwen4-35b-a3b` | open_weights | `qwen/qwen4-35b-a3b` | Morph (1), Inworld (1), Darkbloom (2), Makora (1) | 5 | 0 | 379 | 209 | 0.000077 | 652 / 436 / 1022 |
| `mistralai/mistral-small-2603` | open_weights | `mistralai/mistral-small-2603` | Mistral (5) | 5 | 0 | 332 | 30 | 0.000067 | 469 / 378 / 638 |
| `meta-llama/llama-3.2-3b-instruct` | small | `meta-llama/llama-3.2-3b-instruct` | Parasail (5) | 5 | 0 | 356 | 55 | 0.000036 | 346 / 314 / 385 |
| **Total** | | | | **25** | **0** | **1820** | **1560** | **0.014397** | |

The 25 calls ran one after another and the whole command took about 30 seconds.

## Judge runs

The judge is `anthropic/claude-sonnet-5.5` with temperature 0.0, max_tokens 500 and a
strict JSON schema for the verdict. Every structured request was accepted and all 75
verdicts were read: none was unparsed and none failed.

| Run | Prompt | Written to | Served model | Provider | Answers | Paid calls | From cache | Failed | Prompt tokens | Completion tokens | Cost (USD) | Latency mean / min / max |
|---|---|---|---|---|---|---|---|---|---|---|---|---|
| `judge-20261221T010408Z-dea1` | v1 | `judge_v1.csv` | `anthropic/claude-sonnet-5.5` | Anthropic (4), Azure (4), Google (5) | 25 | 13 | 12 | 0 | 18393 | 840 | 0.044734 | 1656 / 1017 / 3106 |
| `judge-20261221T010443Z-00e2` | v2 | `judge_v2.csv` | `anthropic/claude-sonnet-5.5` | Google (2), Azure (8), Anthropic (3) | 25 | 13 | 12 | 0 | 21604 | 2383 | 0.066368 | 2343 / 1895 / 3420 |
| `judge-20261221T010514Z-b569` | v2 (configured) | `resultados_demo.csv` | `anthropic/claude-sonnet-5.5` | none (cache) | 25 | 0 | 25 | 0 | 0 | 0 | 0.000000 | n/a / n/a / n/a |

A judge run grades 25 answers with 13 paid calls because the judge never sees which model
wrote an answer: two models that give the same answer to the same case produce the same
request, and the second one is served from the cache. The 25 answers hold 13 distinct pairs
of case and answer.

## Errors

None. Every request returned HTTP 200 at the first attempt, no answer was empty or cut at
the token limit, and no model id or parameter was refused.

## Cache and merge check

| Check | Before | After | Result |
|---|---|---|---|
| HTTP requests logged, around the second evaluation (`20261221T010522Z-228e`) | 51 | 51 | 0 new requests: 25 of 25 calls served from the cache |
| HTTP requests logged, around the third judge run (`judge-20261221T010514Z-b569`) | 51 | 51 | 0 new requests: 25 of 25 verdicts served from the cache |
| Judge columns of `resultados_demo.csv`, around the second evaluation | 25 grades | 25 grades | Every `correccion_juez` and `justificacion_juez` cell is unchanged |
| `rtf judge` after the second evaluation | | | "Answers to judge: 0 of 25": the merge kept every judge grade |

The only cells the second evaluation changed are the 25 `ejecucion` cells, which now name
`20261221T010522Z-228e`. That is the intended behaviour: a row carries the id of the last run that
produced its answer, and the raw log of that run holds the full response, marked
`"cached": true`. Records served from the cache are counted as calls but not as tokens or
cost in the evidence pages, so nothing is paid for or reported twice.

`rtf run` was checked the same way with `--out` and `--data-dir` pointing outside the
repository: 25 of 25 calls came from the cache and no request was sent.

## The 25 demo answers

Answers are shortened to 160 characters; none needed it (the longest has 109). A line
break inside an answer is shown as ⏎. The grade is the one in `correccion_juez` of
`resultados_demo.csv`: the judge model with prompt v2, not a human grade.

| Case | Model | Answer | Judge grade |
|---|---|---|---|
| 1 | `google/gemini-4-neon` | `Azul` | correcta |
| 1 | `meta-llama/llama-3.2-3b-instruct` | `Azul.` | correcta |
| 1 | `mistralai/mistral-large-4-0` | `Azul` | correcta |
| 1 | `mistralai/mistral-small-2603` | `Azul` | correcta |
| 1 | `qwen/qwen4-35b-a3b` | `Azul` | correcta |
| 2 | `google/gemini-4-neon` | `10` | correcta |
| 2 | `meta-llama/llama-3.2-3b-instruct` | `El número que sigue en la serie es: 10.` | correcta |
| 2 | `mistralai/mistral-large-4-0` | `El número que sigue es **10**.` | correcta |
| 2 | `mistralai/mistral-small-2603` | `El número que sigue en la serie es **10**.` | correcta |
| 2 | `qwen/qwen4-35b-a3b` | `El número que sigue es **10**. ⏎ La serie aumenta de 2 en 2 (números pares consecutivos): 2, 4, 6, 8, **10**.` | correcta |
| 3 | `google/gemini-4-neon` | `CASA` | correcta |
| 3 | `meta-llama/llama-3.2-3b-instruct` | `LA PALABRA ES: CASA` | correcta |
| 3 | `mistralai/mistral-large-4-0` | `CASA` | correcta |
| 3 | `mistralai/mistral-small-2603` | `CASA` | correcta |
| 3 | `qwen/qwen4-35b-a3b` | `CASA` | correcta |
| 4 | `google/gemini-4-neon` | `7` | correcta |
| 4 | `meta-llama/llama-3.2-3b-instruct` | `7` | correcta |
| 4 | `mistralai/mistral-large-4-0` | `7` | correcta |
| 4 | `mistralai/mistral-small-2603` | `7` | correcta |
| 4 | `qwen/qwen4-35b-a3b` | `7` | correcta |
| 5 | `google/gemini-4-neon` | `manzana, pera, uva` | correcta |
| 5 | `meta-llama/llama-3.2-3b-instruct` | `Aquí te dejo la lista ordenada alfabéticamente con comas: ⏎ manzana, pera, uva` | correcta |
| 5 | `mistralai/mistral-large-4-0` | `manzana, pera, uva` | correcta |
| 5 | `mistralai/mistral-small-2603` | `pera, manzana, uva` | incorrecta |
| 5 | `qwen/qwen4-35b-a3b` | `manzana, pera, uva` | correcta |

## What the run showed about the tooling

- A full pass works against the real API: evaluation, both judge prompts, the merge, the
  cache, the raw logs, the manifests and the evidence pages. No bug was found, so no code
  changed.
- OpenRouter served `qwen/qwen4-35b-a3b` from four different providers in five calls, and
  the judge from three. The provider of every call is in the raw log. A provider can run its
  own build of an open-weights model, so on the real dataset this is a source of variation
  between calls that the shared parameters do not remove.
- `google/gemini-4-neon` spent 790 completion tokens on five one-word answers because its
  hidden reasoning counts as completion tokens. It is the reason `max_tokens` needs room
  above the visible answer.
- The OpenRouter catalogue does not list `temperature` among the parameters of the judge
  model. The request was accepted with it; whether the provider applied it cannot be told
  from the response.

## Files

| Evidence | Location |
|---|---|
| Answers and judge grades | [`examples/demo/resultados_demo.csv`](../../examples/demo/resultados_demo.csv) |
| Judge grades per prompt variant | [`examples/demo/judge_v1.csv`](../../examples/demo/judge_v1.csv), [`examples/demo/judge_v2.csv`](../../examples/demo/judge_v2.csv) |
| Raw API exchanges | `data/raw/20261221T010307Z-5cee.jsonl`, `data/raw/20261221T010522Z-228e.jsonl`, `data/raw/judge-20261221T010408Z-dea1.jsonl`, `data/raw/judge-20261221T010443Z-00e2.jsonl`, `data/raw/judge-20261221T010514Z-b569.jsonl` |
| Run manifests | The files of the same names in `data/runs/`, with the extension `.json` |
| Generated page per run | [`runs.md`](runs.md) |
| HTTP request log of the guard | [`live-smoke-http-attempts.log`](live-smoke-http-attempts.log) |
| Comparison of the two judge prompts | [`judge-ab-demo.md`](judge-ab-demo.md) |

## Secret check

The key was read from `.env` by the tool and never printed. After the run, the whole
working tree except `.env` (the run records, the cache and the guard log included) and the
whole git history were searched for the exact value of the key, printing counts only: 0
files and 0 lines. A search for the five-character prefix that every OpenRouter key starts
with finds 0 lines in `data/`, `examples/`, `docs/evidence/` and `.cache/`. Elsewhere in
the repository the prefix appears only in the redaction module and in four test files,
which use made-up keys to test the redaction.
