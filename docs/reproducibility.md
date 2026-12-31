# Reproducibility

How to repeat the evaluation, and what can and cannot be reproduced exactly.

## Environment

The project needs Python 3.12 or later and [uv](https://docs.astral.sh/uv/). The file
`uv.lock` pins the exact version of every dependency, direct and transitive.

```bash
git clone https://github.com/obezeq/rumor-to-fact.git
cd rumor-to-fact
uv sync --locked            # fails instead of silently updating the lock file
cp .env.example .env        # then set OPENROUTER_API_KEY; .env is git-ignored
```

`.python-version` selects the interpreter that uv installs. CI runs the same `uv sync --locked`
on every push, so a lock file that no longer matches `pyproject.toml` is caught there.

## The inputs of a run

A run is fully described by four things, all of them in the repository:

| Input | File |
|---|---|
| The test cases | `casos.csv` |
| The evaluated models, their kind, and the judge | `config/evaluation.toml` |
| The shared request parameters (temperature, maximum tokens, seed, repetitions, the optional reasoning effort, and whether providers must honour all of them) | The `[params]` table of `config/evaluation.toml` |
| The system prompt and the judge prompts | `config/prompts/` |

## The commands, in order

```bash
uv run rtf validate         # 1. check casos.csv before spending anything
uv run python evaluar.py    # 2. evaluated models answer every case (same as: uv run rtf run)
uv run rtf grade            # 3. type a grade for each answer, blind to the model
uv run rtf judge            # 4. the judge model grades the same answers
uv run rtf report           # 5. regenerate the AUTO blocks of README.md
uv run rtf report --check   # 6. verify that README.md matches the data (what CI runs)
uv run rtf evidence         # 7. summarise every run into docs/evidence/
```

`uv run rtf status` summarises how far the data is along these steps. Steps 2 and 4 call the
OpenRouter API and cost money; the other steps are local.

Step 2 can be rehearsed first: `uv run python evaluar.py --dry-run` needs no network and no
API key. It writes labelled placeholder answers, a raw log and a manifest under the
git-ignored `.cache/dry-run/` folder and leaves `resultados.csv` alone. A dry run pointed
with `--out` at a file that holds real answers is refused.
`uv run rtf judge --dry-run` prints the first request the judge would receive and writes
nothing.

Two options change how step 2 runs, not what it sends. `--models` runs only the model ids
it names and keeps the rows of the other models:

```bash
uv run python evaluar.py --models mistralai/mistral-small-2603 google/gemini-4-neon
uv run rtf run -m mistralai/mistral-small-2603 -m google/gemini-4-neon
```

`uv run rtf run --workers 4` keeps up to four API calls in flight at the same time; the
default is one call at a time, and `evaluar.py` always uses one.

The quality gates are local too and do not need an API key:

```bash
uv run ruff check .
uv run ruff format --check .
uv run mypy src
uv run pytest -q
```

`make check` runs the four of them. The tests never touch the network: they use an in-memory
chat client or mocked HTTP responses. CI runs the same gates on every push, with a coverage
floor on the tests and the check of the README:

```bash
uv run pytest -q --cov --cov-report=term-missing --cov-fail-under=95
uv run rtf report --check
```

The author grades in the repository were not typed with step 3: the author graded on a separate sheet. The
extra set of 18 synthetic cases, with its own answers and grades, is in
[`data/synthetic/`](../data/synthetic/README.md); the commands above do not read it.

The output of the gates at the time of the live smoke run is kept in
[`evidence/quality-gates.md`](evidence/quality-gates.md) and
[`evidence/test-report.md`](evidence/test-report.md).

## Trying the tooling on the demo fixtures

The fixtures in `examples/demo/` are AI-written toy cases that exist only to test the
tooling. Offline, with no key:

```bash
uv run python evaluar.py --cases examples/demo/casos_demo.csv --dry-run
```

Against the real API, the commands of the smoke run of 2026-12-21 were:

```bash
uv run python evaluar.py --cases examples/demo/casos_demo.csv --out examples/demo/resultados_demo.csv
uv run rtf judge --cases examples/demo/casos_demo.csv --results examples/demo/resultados_demo.csv --prompt-version v1 --out examples/demo/judge_v1.csv
uv run rtf judge --cases examples/demo/casos_demo.csv --results examples/demo/resultados_demo.csv --prompt-version v2 --out examples/demo/judge_v2.csv
uv run rtf judge --cases examples/demo/casos_demo.csv --results examples/demo/resultados_demo.csv
uv run rtf evidence
```

That run sent 51 requests and cost 0.125499 US dollars; its report is
[`evidence/live-smoke-run.md`](evidence/live-smoke-run.md). The cache is not committed, so
repeating these commands in a fresh clone calls the API again, replaces the ungraded demo
answers with the new ones and adds a raw log and a manifest per run under `data/`.

## Comparing versions of the judge prompt

Each version of the judge prompt is a file `config/prompts/judge_<version>.md`. To compare
two of them, grade every answer with each version into its own file and then measure each
file against the author grades:

```bash
uv run rtf judge --prompt-version v1 --out judge-v1.csv
uv run rtf judge --prompt-version v2 --out judge-v2.csv
uv run rtf ab-judge --variant v1=judge-v1.csv --variant v2=judge-v2.csv
```

The grades of the two versions on the 15 cases are kept in `data/judge/`, so their comparison can be
repeated without calling the API:

```bash
uv run rtf ab-judge --variant v1=data/judge/v1.csv --variant v2=data/judge/v2.csv
```

With `--out`, `resultados.csv` is read and not modified. `rtf ab-judge` takes the author
grades from `resultados.csv` and scores every version on the same answers: those the author
graded and every version graded. For each version it prints its coverage (the share of the
author-graded answers for which it produced a grade), the number of answers compared, the
raw agreement and Cohen's kappa. It names a winner only when at least ten answers are
compared and every version has the same coverage, so a prompt whose replies often cannot be
parsed is not rewarded for the answers it dropped.

Without `--out`, `rtf judge` fills only the answers that have no judge grade, and refuses to
do so with a judge model or a prompt version other than the one that graded the rest (it
reads the last judge manifest in `data/runs/`). `--all` judges every answer again.

## The cache

Responses are cached on disk under `.cache/llm/`, which is git-ignored. The key is the
SHA-256 hash of the canonical JSON of the whole request: model, messages, temperature,
maximum tokens, seed, response format, reasoning effort and the provider requirement. The
consequences are:

- Running the same command twice does not call the API again for the calls that were
  answered. A failed call, an empty answer and an answer cut at `max_tokens` are not cached:
  they are sent, and paid, again.
- An answer cut at `max_tokens` will mostly be cut again if the same request is repeated.
  Raise `max_tokens` in `config/evaluation.toml` for every model instead. That changes every
  request, so all the answers are asked again: settle it before grading.
- Changing a case, a prompt, a parameter or a model changes the key, so only the affected
  requests are sent again.
- `--no-cache` (on `evaluar.py`, `rtf run` and `rtf judge`) or deleting `.cache/llm/` forces
  fresh calls. Do this to measure how stable the answers are, not to reproduce a past run:
  the past run is in `data/raw/`.
- A fresh call rarely returns the same text. A row that the author has already graded
  therefore keeps its stored answer and its grades; the new answer is only in the raw log.
  `--replace-graded` replaces graded rows too, after copying the previous file to
  `data/runs/<run id>.resultados-before.csv`.
- A judge reply is cached only when its verdict could be read, so an unparsed reply is asked
  again on the next run.
- Repetitions need a seed: repetition `n` uses `seed + n - 1`. Without a seed every
  repetition would be the same request, answered once and copied, so the config rejects
  `repetitions` above 1 with no seed.

The cache is a convenience, not evidence. The evidence is the raw log.

## Call and cost accounting

The number of API calls follows from the inputs:

| Step | Calls |
|---|---|
| `rtf run` | cases x evaluated models x repetitions |
| `rtf judge` | at most one per answer that has no judge grade yet |

With the shipped config (five evaluated models, one repetition) and the 15 cases of `casos.csv`,
a full run makes 75 calls and a full judge pass makes at most the same number. The judge never sees which model wrote an answer, so two models that
give the same answer to the same case produce the same request, and the second one is served
from the cache: in the smoke run, 25 answers needed 13 paid judge calls. A request that fails
with a rate limit, a server error or a timeout is retried with exponential backoff, up to
four attempts.

Every completion carries what the API reports about it: the provider that served it, the
prompt and completion tokens, the cost in US dollars when OpenRouter returns it, the latency,
the reason it stopped, and whether the answer came from the cache. An evaluation run appends
each raw exchange to `data/raw/<run id>.jsonl` and writes a manifest to
`data/runs/<run id>.json`; a judge run does the same under the name `judge-<run id>`, and its
raw log keeps the judge's full reply. No price is hard-coded anywhere: the cost of a run is
the sum of what the API reported for the calls it paid for. A call served from the cache
is counted as a call and adds no tokens and no cost, because it was paid for in the run
that made it.

## What is not exactly reproducible

- **The answers of the models.** A temperature of 0 and a fixed seed reduce variation but do
  not guarantee identical output: providers may ignore the seed, route a request to different
  hardware, or update a model behind the same id. A fresh run can therefore differ from the
  recorded one: in the [live run of 2026-12-22](evidence/realistic-live-run.md) an identical
  request to one model failed and then succeeded. With one repetition per case, a single
  answer does not show how stable it is; `repetitions = 3` would, at the price of three times
  as many answers to grade.
- **The catalogue.** A model id can be retired. The config records the ids used; the raw
  logs record what they answered.
- **The author grades.** They are the author's reading of each answer with the criteria in `casos.csv`, and
  another person could grade differently. They are stored in `resultados.csv`, and re-running the models never
  overwrites them: a graded row is replaced only with `--replace-graded`.
- **The link between a result and its case.** Results are tied to cases by `id` only. If a
  case is edited or renumbered after a run, the stored answers and grades still point at that
  id, and no command says that they no longer match. See
  [After changing a case](#after-changing-a-case).

What is exactly reproducible is everything downstream of the stored files: given the
committed `casos.csv` and `resultados.csv`, `uv run rtf report` always produces the same
tables.

## After changing a case

Running `evaluar.py` and `rtf judge` again is not enough once the case has been graded: a
graded row keeps its old answer, and by default the judge only grades answers that have no judge grade.

- **After changing `entrada`**, let the new answers replace the graded ones, then grade what
  lost its grade:

  ```bash
  uv run python evaluar.py --replace-graded
  uv run rtf grade
  uv run rtf judge
  ```

  Do it on the machine that holds `.cache/llm/`. The other cases are then answered from the
  cache with the same text and keep their grades. Without the cache every case is asked
  again, and each answer that comes back different loses its grade. The previous file is
  copied to `data/runs/<run id>.resultados-before.csv` before any grade is removed.
- **After changing only `criterio` or `respuesta_esperada`**, the answers are still valid and
  the grades are not. `uv run rtf grade --all` offers every answer again and
  `uv run rtf judge --all` judges every answer again; judge requests that did not change come
  from the cache.
