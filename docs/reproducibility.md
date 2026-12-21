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
| The shared sampling parameters (temperature, maximum tokens, seed, repetitions) | The `[params]` table of `config/evaluation.toml` |
| The system prompt and the judge prompts | `config/prompts/` |

## The commands, in order

```bash
uv run rtf validate         # 1. check casos.csv before spending anything
uv run python evaluar.py    # 2. evaluated models answer every case (same as: uv run rtf run)
uv run rtf grade            # 3. human grading, blind to the model
uv run rtf judge            # 4. the judge model grades the same answers
uv run rtf report           # 5. regenerate the AUTO blocks of README.md
uv run rtf report --check   # 6. verify that README.md matches the data (what CI runs)
uv run rtf evidence         # 7. summarise every run into docs/evidence/
```

`uv run rtf status` summarises how far the data is along these steps. Steps 2 and 4 call the
OpenRouter API and cost money; the other steps are local.

Step 2 can be rehearsed first: `uv run python evaluar.py --dry-run` needs no network and no
API key. It writes labelled placeholder answers, a raw log and a manifest under the
git-ignored `.cache/dry-run/` folder and leaves `resultados.csv` alone.
`uv run rtf judge --dry-run` prints the first request the judge would receive and writes
nothing.

The quality gates are local too and do not need an API key:

```bash
uv run ruff check .
uv run ruff format --check .
uv run mypy src
uv run pytest -q
```

`make check` runs the four of them. The tests never touch the network: they use an in-memory
chat client or mocked HTTP responses.

## Comparing versions of the judge prompt

Each version of the judge prompt is a file `config/prompts/judge_<version>.md`. To compare
two of them, grade every answer with each version into its own file and then measure each
file against the human grades:

```bash
uv run rtf judge --prompt-version v1 --out judge-v1.csv
uv run rtf judge --prompt-version v2 --out judge-v2.csv
uv run rtf ab-judge --variant v1=judge-v1.csv --variant v2=judge-v2.csv
```

With `--out`, `resultados.csv` is read and not modified. `rtf ab-judge` takes the human
grades from `resultados.csv` and prints, for each version, the number of answers compared,
the raw agreement and Cohen's kappa.

## The cache

Responses are cached on disk under `.cache/llm/`, which is git-ignored. The key is the
SHA-256 hash of the canonical JSON of the whole request: model, messages, temperature,
maximum tokens, seed and response format. The consequences are:

- Running the same command twice does not call the API again and does not cost anything.
- Changing a case, a prompt, a parameter or a model changes the key, so only the affected
  requests are sent again.
- Deleting `.cache/llm/` forces fresh calls. Do this to measure how stable the answers are,
  not to reproduce a past run: the past run is in `data/raw/`.

The cache is a convenience, not evidence. The evidence is the raw log.

## Call and cost accounting

The number of API calls follows from the inputs:

| Step | Calls |
|---|---|
| `rtf run` | cases x evaluated models x repetitions |
| `rtf judge` | one per answer that has no judge grade yet |

With the shipped config (five evaluated models, one repetition) and the 15 to 20 cases that
the assignment asks for, a full run makes 75 to 100 calls and a full judge pass makes the
same number. A request that fails with a rate limit, a server error or a timeout is retried
with exponential backoff, up to four attempts.

Every completion carries what the API reports about it: the provider that served it, the
prompt and completion tokens, the cost in US dollars when OpenRouter returns it, the latency,
and whether the answer came from the cache. An evaluation run appends each raw exchange to a
JSONL file under `data/raw/` and writes a manifest under `data/runs/`. No price is hard-coded
anywhere: the cost of a run is the sum of what the API reported for its calls.

## What is not exactly reproducible

- **The answers of the models.** A temperature of 0 and a fixed seed reduce variation but do
  not guarantee identical output: providers may ignore the seed, route a request to different
  hardware, or update a model behind the same id. A fresh run can therefore differ from the
  recorded one.
- **The catalogue.** A model id can be retired. The config records the ids used; the raw
  logs record what they answered.
- **The human grades.** They are a judgement made by the author with the criteria in
  `casos.csv`. They are stored in `resultados.csv`, and re-running the models never
  overwrites them unless the answer itself changed.

What is exactly reproducible is everything downstream of the stored files: given the
committed `casos.csv` and `resultados.csv`, `uv run rtf report` always produces the same
tables.
