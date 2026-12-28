# Architecture

This document explains how the tooling behind the evaluation is organised and why. It
describes code only; the linguistic content of the project is in the [README](../README.md).

## Layers

The package `rumor_to_fact` uses a src layout and is split into layers. Dependencies point
inwards: entry points depend on use cases, use cases depend on the domain and on ports, and
adapters implement the ports. Nothing in the domain or in the use cases imports an HTTP
library or knows about OpenRouter.

| Layer | Modules | Responsibility |
|---|---|---|
| Domain | `domain.py` | The vocabulary of the project as frozen pydantic models: `Case`, `ModelSpec`, `ModelKind`, `RunParams`, `Grade`, `ResultRow`. No input or output. |
| Port | `llm/base.py` | `ChatClient`, a `Protocol` with one method, `complete(request) -> ChatResult`, plus the request and result models. |
| Adapters | `llm/openrouter.py`, `llm/cache.py`, `llm/fake.py`, `storage/`, `settings.py` | The OpenRouter HTTP client, the on-disk response cache, the in-memory fake used by the tests, the CSV and JSONL files, and the loaders for `.env` and `config/evaluation.toml`. |
| Use cases | `evaluation/`, `judging/`, `grading/`, `analysis/`, `validation.py`, `reporting/` | Running the cases, asking the judge, the blind grading session, accuracy and agreement, checking `casos.csv`, and rendering the README blocks and the evidence. |
| Entry points | `cli/`, `evaluar.py` | The `rtf` command (Typer) and the script that the assignment names. They parse arguments, build the adapters and call the use cases. |

## Data flow

The data moves through three stages, and each stage can be rebuilt from the one before it.

| Stage | Files | Written by | Rule |
|---|---|---|---|
| Bronze | `data/raw/*.jsonl`, `data/runs/*.json` | `rtf run`, `evaluar.py`, `rtf judge` | Raw API exchanges, append-only and never edited, plus one manifest per run with the prompt, the parameters and the models. Credentials are scrubbed before a line is written. |
| Silver | `resultados.csv` | `rtf run`, `rtf grade`, `rtf judge` | One row per case, model and repetition: the answer, the author grade and the judge grade. |
| Gold | The `AUTO` blocks of `README.md`, `docs/evidence/` | `rtf report`, `rtf evidence` | The README tables are computed from the silver file, the evidence pages from the bronze files. Never edited by hand; `rtf report --check` fails in CI when the README blocks are stale. |

The extra set in `data/synthetic/` keeps its own cases, answers and grades. `rtf report` does not read it.

```mermaid
flowchart LR
    cases["casos.csv<br/>test cases"]
    config["config/evaluation.toml<br/>models, parameters, judge, prompts, case groups"]
    api[("OpenRouter API")]

    subgraph bronze["Bronze: raw evidence"]
        raw["data/raw/*.jsonl<br/>data/runs/*.json"]
    end
    subgraph silver["Silver: answers and grades"]
        results["resultados.csv"]
    end
    subgraph gold["Gold: generated report"]
        readme["README.md AUTO blocks"]
        evidence["docs/evidence/"]
    end

    cases --> validate["rtf validate"]
    cases --> run["rtf run / evaluar.py"]
    config --> run
    run <-->|"ChatClient"| api
    run --> raw
    run --> results
    results --> grade["rtf grade<br/>author, blind"]
    grade --> results
    results --> judge["rtf judge<br/>LLM judge"]
    config --> judge
    judge <-->|"ChatClient"| api
    judge --> results
    cases --> report["rtf report"]
    results --> report
    config --> report
    report --> readme
    raw --> summarise["rtf evidence"]
    summarise --> evidence
```

## Design decisions (SOLID)

**Single responsibility.** Each module has one reason to change. `storage/results.py` knows
the CSV format of `resultados.csv` and nothing about models; `analysis/` holds pure functions
over rows and never reads a file; `reporting/readme.py` only replaces the text between two
markers. A change in the CSV format, in a metric or in the layout of the README touches one
module.

**Open for extension, closed for modification.** New behaviour is added without editing
existing code. A new model is a new entry in `config/evaluation.toml`, and so is a new group of
cases for the results-by-task table (`[[case_groups]]`, read only by `rtf report`). A new
version of the judge prompt is a new file `config/prompts/judge_<version>.md`, which
`rtf ab-judge` can compare against the others. A new command is a new module `cli/<name>.py` that exposes
`register(app)`, plus one new entry in `COMMAND_MODULES` in `cli/app.py`.

**Liskov substitution.** Every chat client can stand in for any other. `OpenRouterClient`
talks to the network, `CachedChatClient` wraps another client and answers repeated requests
from disk, and `FakeChatClient` answers from memory. The use cases cannot tell them apart.

**Interface segregation.** The port is as small as it can be: one method. Use cases receive
only what they need as plain arguments (cases, rows, a client, the judge config), so a
function that computes agreement cannot reach the network or the file system.

**Dependency inversion.** The use cases depend on the `ChatClient` protocol, not on `httpx`
or on OpenRouter. The entry points choose the concrete client and pass it in. This is what
lets the whole test suite run without the network: tests inject `FakeChatClient`.

## Guarantees the design protects

These are the failure modes the code is built and tested against.

1. **Re-running never destroys author grades.** `merge_run` matches rows by case, model and
   repetition. A row with an author grade keeps its answer and its grades whatever the new
   run returned; only `--replace-graded` lets a run replace it, after a backup. A failed
   call or a dry-run placeholder never replaces a stored answer.
2. **CSV cells round-trip exactly.** Commas, quotes, line breaks, accents and «angle quotes»
   are written as UTF-8 without a byte order mark and read back unchanged. Git is told not
   to normalise line endings in `*.csv` files.
3. **One failing model does not abort a run.** An error of any kind, an empty answer or a
   truncated answer becomes a row with an explicit error marker, and the run continues. The
   results file is saved every few calls and when the run is interrupted.
4. **A malformed judge reply is never guessed.** The parser accepts only JSON objects at the
   top level of the reply, tolerating code fences and surrounding prose. A reply with a
   malformed object, with two different grades or with no grade is marked as unparsed.
5. **Empty files are a valid state.** With a header-only `casos.csv` or `resultados.csv`,
   every command prints a clear message and exits with status 0, and no metric divides by
   zero.
6. **Secrets stay out of every file.** The API key is read from `.env` into a `SecretStr`.
   One module, `redaction.py`, removes the key and any key-shaped text: the OpenRouter
   adapter applies it to every response before anything is cached, logged or written, and
   the raw log and the evidence pages apply it again. See [SECURITY.md](../SECURITY.md).

## Fair comparison

The assignment requires the same system prompt and the same parameters for every model. The
config file has one `[params]` table and one `system_prompt_file` for all models, and the
model entries have no field that could override them, so an unfair run cannot be configured
by accident.
