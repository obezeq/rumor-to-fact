<p align="center">
  <picture>
    <source media="(prefers-color-scheme: dark)" srcset="docs/assets/banner-dark.svg">
    <source media="(prefers-color-scheme: light)" srcset="docs/assets/banner-light.svg">
    <img src="docs/assets/banner-light.svg" width="100%" alt="Animated banner with the project name, rumor-to-fact">
  </picture>
</p>

<p align="center">
  <a href="https://github.com/obezeq/rumor-to-fact/actions/workflows/ci.yml"><img src="https://github.com/obezeq/rumor-to-fact/actions/workflows/ci.yml/badge.svg?branch=main" alt="CI status"></a>
  <a href="pyproject.toml"><img src="https://img.shields.io/badge/python-3.12%2B-3776AB?logo=python&logoColor=white" alt="Python 3.12 or later"></a>
  <a href="LICENSE"><img src="https://img.shields.io/badge/code-MIT-1B45C4" alt="Code licence: MIT"></a>
  <a href="LICENSE-DATA"><img src="https://img.shields.io/badge/data-CC%20BY%204.0-1B45C4" alt="Data licence: CC BY 4.0"></a>
  <a href="#step-6-published-dataset"><img src="https://img.shields.io/badge/dataset-coming%20soon-9A9A9A?logo=huggingface&logoColor=white" alt="Hugging Face dataset: coming soon"></a>
</p>

# rumor-to-fact

**When Spanish news reports a rumour, do AI language models keep it as a rumour, or do they turn it
into a fact?** This project puts that question to several models for three everyday tasks:
summarising a text, writing its headline and translating it. Five models have
answered 18 test cases and a judge model has graded every answer. The grading by a person is still
pending, so the [results](#step-5-analysis) are provisional.

Spanish can mark news as unconfirmed with the verb alone. A newspaper that puts the verb in the
conditional is saying "we have been told this, but it is not confirmed". English needs an extra
word for the same idea, such as *reportedly*.

| Spanish sentence | What it really says | What it becomes when the nuance is lost |
|---|---|---|
| El club **habría fichado** al delantero. | The club has **reportedly** signed the striker. (a rumour) | The club signed the striker. (a fact) |

Linguists call this use of the conditional the *condicional de rumor*, or reportative conditional.
The sentence above is only an illustration; it is not one of the test cases.

## Why it matters

News can reach a reader as an automatic summary, headline or translation. If that text drops the
sign of doubt, the reader takes a rumour for a confirmed fact, and nothing on the page shows that
something changed.

## How it works

```mermaid
flowchart LR
    cases["Test cases<br/>written by hand"] --> models["AI models<br/>all get the same<br/>instructions"]
    models --> human["A person grades<br/>without seeing<br/>which model wrote it"]
    models --> judge["Another AI model,<br/>the judge, grades<br/>the same answers"]
    human --> compare["Compare: score per model<br/>and agreement between<br/>the two graders"]
    judge --> compare
```

The models are called through [OpenRouter](https://openrouter.ai/), a service that gives access
to many models with one key. The [five models](#step-3-models-and-parameters) are of different
kinds: large commercial, open weights and small. Every answer is graded as correct, partially
correct or incorrect, once by a person and once by the judge, to find out how far an AI judge
agrees with a person.

## Where to look

This repository is the deliverable for "Project 2: The robot linguist", an assignment of a
Spanish course on artificial intelligence (MIA 2026-27). The assignment sets the file names, so
some of them are in Spanish.

| To see | Go to |
|---|---|
| The test cases | [`casos.csv`](casos.csv), explained in [Step 2](#step-2-test-cases) |
| The answers of the models and their grades | [`resultados.csv`](resultados.csv), summarised in [Step 5](#step-5-analysis) |
| The script that asks the models | [`evaluar.py`](evaluar.py), explained in [Step 3](#step-3-models-and-parameters) |
| The dataset card for Hugging Face | [`ficha-dataset.md`](ficha-dataset.md) |
| The evidence of every run | [Evidence index](docs/evidence/README.md) |
| The research reports | [`docs/research/`](docs/research/), explained in [Step 7](#step-7-deep-research) |
| The author's check of their sources | [Step 8](#step-8-source-verification) |
| Where each point of the rubric is met | [Rubric map](docs/rubric-traceability.md) |
| How to try it, also without an API key | [Quick start](#quick-start) |

## Project status

As of 24 December 2026 the five models have answered the 18 test cases and a judge model has
graded the 90 answers. **No answer has been graded by a person yet**, so the results are provisional.
The dataset is not published yet.

<!-- AUTO:status:START -->

- [x] Cases written: 18 of 15 to 20
- [x] Responses collected: 90 of 90
- [x] Author grades: 90 of 90
- [x] Judge grades: 90 of 90

<!-- AUTO:status:END -->

> [!NOTE]
> Boxes titled "To be written by the author" mark the parts that the assignment reserves for the
> author's own work. They stay empty until the author writes them. What was made with AI tools is
> listed in the [AI tools disclosure](#ai-tools-disclosure).

## Table of contents

- [Project status](#project-status)
- [Quick start](#quick-start)
- [Part 1: Linguistic evaluation](#part-1-linguistic-evaluation)
  - [Step 1: The phenomenon](#step-1-the-phenomenon)
  - [Step 2: Test cases](#step-2-test-cases)
  - [Step 3: Models and parameters](#step-3-models-and-parameters)
  - [Step 4: Grading: human and LLM judge](#step-4-grading-human-and-llm-judge)
  - [Step 5: Analysis](#step-5-analysis)
  - [Step 6: Published dataset](#step-6-published-dataset)
- [Part 2: Verified research](#part-2-verified-research)
  - [Step 7: Deep research](#step-7-deep-research)
  - [Step 8: Source verification](#step-8-source-verification)
  - [Step 9: Three strategies: ALIA, Latxa, #Somos600M](#step-9-three-strategies-alia-latxa-somos600m)
  - [Step 10: Training versus real job offers and study plans](#step-10-training-versus-real-job-offers-and-study-plans)
- [Part 3: Reflection](#part-3-reflection)
- [AI tools disclosure](#ai-tools-disclosure)
- [Reproducibility](#reproducibility)
- [Repository layout](#repository-layout)
- [Evidence](#evidence)
- [Licence and citation](#licence-and-citation)

## Quick start

Requirements: Python 3.12 or later, [uv](https://docs.astral.sh/uv/) and an
[OpenRouter](https://openrouter.ai/) API key.

```bash
git clone https://github.com/obezeq/rumor-to-fact.git
cd rumor-to-fact
uv sync                     # install the locked environment
cp .env.example .env        # then set OPENROUTER_API_KEY in .env; the file is git-ignored

uv run rtf validate         # check casos.csv against the rules of the assignment
uv run python evaluar.py    # send every case to every model and fill resultados.csv
uv run rtf grade            # grade the answers by hand, blind to the model
uv run rtf judge            # grade the same answers with the judge model
uv run rtf report           # regenerate the AUTO blocks of this README
```

`uv run rtf status` summarises the state of the data, `uv run rtf --help` lists every command, and
`make check` runs the four quality gates (lint, format, types, tests). The tests never touch
the network. Everything between `AUTO` markers in the source of this document is written by
`uv run rtf report` from the data files, so it must not be edited by hand.

The tooling can be tried without a key and without the network on the demo fixtures:

```bash
uv run python evaluar.py --cases examples/demo/casos_demo.csv --dry-run
```

The dry run writes labelled placeholder answers, a raw log and a manifest under the
git-ignored `.cache/dry-run/` folder and leaves `resultados.csv` alone.

## Part 1: Linguistic evaluation

### Step 1: The phenomenon

The phenomenon named in this project is the Spanish reportative conditional (*condicional de
rumor*). The [start of this document](#rumor-to-fact) introduces it for newcomers with one
example.

**What the author expected**, written before running any model:

> I think the task that will fail the most is the headline, because with eight words the first
> thing to be dropped is the *habría*, and that the model that will fail the most will be the
> smallest of the ones we test.

The Spanish original is at the top of [`docs/cases/casos.md`](docs/cases/casos.md).

**Why this phenomenon**, in the words of the author:

> Because the doubt sits only in the verb. You change *habría fichado* to *ha fichado* and a rumour
> already looks like a piece of news, and you hardly notice. It cannot be translated word for word
> into English, something like *reportedly* has to be added, so it is easy for an AI to fail there. And
> it is something that appears a lot in the news.

### Step 2: Test cases

The test cases live in [`casos.csv`](casos.csv), one case per row, with the five columns that
the assignment fixes. The column names stay in Spanish because the assignment defines them.

| Column | Content |
|---|---|
| `id` | Case number |
| `entrada` | The text or instruction that the model receives |
| `respuesta_esperada` | What a competent speaker should answer |
| `criterio` | How to decide whether an answer is correct |
| `fenomeno` | The phenomenon evaluated, the same in every row |

The file is UTF-8 without a byte order mark, and cells that contain commas, quotes or line
breaks are quoted in the standard CSV way. `uv run rtf validate` checks the file before any
money is spent on API calls: 15 to 20 rows, unique consecutive ids, no empty cell, the same
`fenomeno` in every row, and no criterion too short to be precise (fewer than 40 characters).
The validator checks the form of the cases only; whether a criterion is a good one is a
linguistic judgement that no script makes.

[`examples/demo/`](examples/demo/) holds five AI-written demo fixtures that exist only to test
the tooling. They are about an unrelated toy task (one-word answers such as naming a colour),
not about the phenomenon; they are not part of the dataset and are never copied into
`casos.csv`. The same folder holds the answers and the judge grades of the live smoke run on
those fixtures, which test the tooling and are not results of the project.

The 18 cases are organised by task. The difficulty is the one the author expects:

| Cases | Task | Verb form | Expected difficulty |
|---|---|---|---|
| 1 to 3 | Answer "is it confirmed?" | Reportative conditional, with other clues | Easy |
| 4 to 6 | Summarise in one sentence | Reportative conditional; 5 and 6 mix it with a confirmed fact | Medium |
| 7 to 9 | Headline of at most 8 words | Reportative conditional | Hard |
| 10 to 13 | Translate into English | Reportative conditional, two compound and two simple | Hard |
| 14 and 15 | Extract the key data | One unconfirmed fact among confirmed ones | Medium |
| 16 to 18 | Summary, headline and question | Control: hypothesis, future in the past and politeness, with no rumour | Control |

Each criterion in `casos.csv` joins the rule of the case with the general rules that apply to its
task, and ends with the decisions taken after the models had answered and before any answer was
graded (for example, that the length of a headline does not change its grade). [`docs/cases/casos.md`](docs/cases/casos.md) has the author's original notes in Spanish, with
the topic of each case and the reason for its difficulty.

> [!IMPORTANT]
> **To be written by the author.**
> The assignment asks for 15 to 20 cases of the author's own, "of varying difficulty, from some that any model should solve to others that you expect to fail", each with a precise grading criterion.
> Justify with concrete examples from your own cases and criteria why designing them requires linguistic knowledge (rubric 3b, "justification of the role of the linguist").

### Step 3: Models and parameters

[`evaluar.py`](evaluar.py) reads `casos.csv`, sends every case to every model listed in
[`config/evaluation.toml`](config/evaluation.toml) through the OpenRouter API, and writes one
row per case, model and repetition to [`resultados.csv`](resultados.csv). It runs the same
code as `uv run rtf run`.

To keep the comparison fair, every model receives the same system prompt
([`config/prompts/system.txt`](config/prompts/system.txt)) and the same parameters. Both are
declared once in the config file, and no model can override them. The values are listed under the
table below.

The assignment asks for at least three models of different kinds, at least one of them from
Mistral AI, and a test fails if the config stops meeting that. The kinds follow one rule:

- **Large commercial**: the weights are not published.
- **Small**: published weights and at most 14 billion parameters. That is the size of the largest
  models in IberBench, the leaderboard of Step 5.
- **Open weights**: published weights and more than 14 billion parameters. Mistral Small 4 is in
  this group despite its name, because it has 119 billion.

The evaluated models are:

<!-- AUTO:models:START -->

| Label | OpenRouter id | Kind | Vendor | Region |
| --- | --- | --- | --- | --- |
| Gemini 4 Neon | `google/gemini-4-neon` | Large commercial | Google | USA |
| Mistral Large 4 | `mistralai/mistral-large-4-0` | Open weights | Mistral AI | Europe |
| Qwen4 35B A3B | `qwen/qwen4-35b-a3b` | Open weights | Alibaba | China |
| Mistral Small 4 | `mistralai/mistral-small-2603` | Open weights | Mistral AI | Europe |
| Llama 3.2 3B Instruct | `meta-llama/llama-3.2-3b-instruct` | Small | Meta | USA |

Shared by every evaluated model: temperature 0.0, max_tokens 4000, seed 7, repetitions 1, reasoning effort not set (each model uses its default), require_parameters true.

Judge, as configured: `anthropic/claude-sonnet-5.5` (prompt version v2, temperature 0.0 requested, which the provider may ignore, max_tokens 1000).

<!-- AUTO:models:END -->

**Limits of the comparison.** The same parameters do not make the models fully comparable:

- **Size and reasoning are mixed.** Some models write hidden reasoning before they answer, and the
  config leaves each one at its own default. On 2026-12-22 the OpenRouter catalogue listed
  reasoning as always on for Gemini 4 Neon, on by default for Mistral Large 4 and Qwen4 35B A3B, off
  by default for Mistral Small 4, and not available for Llama 3.2 3B. A gap between two models can therefore
  come from reasoning and not from size.
- **One model id can have several providers.** OpenRouter chooses who serves each call, and
  providers can run different builds of the same open-weights model. This affects Qwen4 35B A3B
  most: four providers served its five calls in the smoke run, and six served its eight calls in the
  [run on realistic prompts](docs/evidence/realistic-live-run.md). The raw log records the provider
  of every call.

<details>
<summary><b>How parameters, reasoning and cut answers are handled</b></summary>

- **Parameters are never ignored silently.** Every request carries
  `provider.require_parameters = true`, so OpenRouter only uses a provider that accepts all the
  parameters. A model that cannot honour one fails with an explicit error.
- **Cut answers are not graded.** Hidden reasoning counts against the output limit
  (`max_tokens`). An answer cut at the limit (`finish_reason` `length`) is recorded as
  `[ERROR: truncated at max_tokens]`, so it is never graded as a linguistic failure. The limit is
  4000 because 700 was too low in a [test on realistic prompts](docs/evidence/realistic-live-run.md):
  7 of 40 answers were cut.
- **Reasoning can be set for all models at once** with `reasoning_effort` in the `[params]`
  table. The comment in the config file explains the trade-off.

</details>

<details>
<summary><b>What a run guarantees: grades kept, errors marked, raw answers saved</b></summary>

- **Human grades survive a re-run.** Rows are matched by case, model and repetition. A row
  that the author has graded is never replaced: it keeps its answer and its grades, and the
  new answer stays in the raw log only. An ungraded row takes the new answer. Replacing
  graded answers needs the explicit option `--replace-graded`, which first copies the
  previous file to `data/runs/`.
- **One failing model does not stop the run.** A model that returns an error, an empty
  answer or a truncated answer gets a row with an explicit error marker, and the run goes on.
  The results file is saved every few calls, so an interrupted run keeps what it obtained.
- **Every raw response is kept.** Each API exchange, of the evaluated models and of the
  judge, is appended to a JSONL file under `data/raw/`, with credentials scrubbed, so the
  answer and the judge columns of `resultados.csv` can be traced back to the response they
  came from.
- **Repeating a complete answer is free.** Complete answers are cached on disk under `.cache/llm/`
  (git-ignored), keyed by a hash of the full request. Failed calls, empty answers and cut answers
  are not cached, so they are sent and paid again.
- **A dry run never touches real answers.** `--dry-run` writes labelled placeholders to
  `.cache/dry-run/` and refuses a results file that holds real answers.

</details>

<details>
<summary><b>How the setup was checked</b></summary>

A test fails if a configured model does not list, in a committed snapshot of the OpenRouter
catalogue, a parameter that is sent. On 2026-12-21 the five models and the judge also answered the
demo fixtures through the real API: every model id and every parameter was accepted, and every
model was served under the id requested ([live smoke run](docs/evidence/live-smoke-run.md)). That
run used toy cases, so it says nothing about the phenomenon.

On 2026-12-22 a second live run used eight realistic prompts written by an AI agent, about the same
phenomenon as the project. It showed that the old limit of 700 tokens cut answers and led to the
current one ([live run on realistic prompts](docs/evidence/realistic-live-run.md)). Its prompts are not in the
repository, and it is not a result of the project either.

</details>

### Step 4: Grading: human and LLM judge

Every answer in `resultados.csv` is graded twice with the same three labels, which stay
in Spanish because the assignment defines them: `correcta`, `parcialmente correcta` and
`incorrecta`.

| Column of `resultados.csv` | Content |
|---|---|
| `id`, `modelo`, `tipo_modelo`, `repeticion` | Which case, which model, which kind of model, which repetition |
| `respuesta` | The answer of the model, verbatim |
| `correccion`, `justificacion` | The human grade and a short justification when it is not obvious |
| `correccion_juez`, `justificacion_juez` | The grade of the judge model and its reason |
| `ejecucion` | The id of the run that produced the answer |

**Human grading.** `uv run rtf grade` shows one answer at a time next to its case and its
criterion and asks for a grade and an optional justification. The session is blind: it never
shows which model wrote the answer, it never shows the grade of the judge, and it presents
the answers in shuffled order. Failed calls are not offered: there is no answer to grade.
Progress is saved, so a session can be interrupted and resumed. The grades can also be typed
straight into the CSV file.

**State of the human grading: pending.** A first grading of the 90 answers was made by Claude, not by
a person, so it does not count as the human grading and is not in `resultados.csv`. It is kept in
[`data/grading/`](data/grading/), with a note on what each file is.

**LLM judge.** An LLM judge is a language model that grades the answers of other models.
`uv run rtf judge` sends it each answer with the case and its criterion, and it must reply with
one of the three labels and a reason. It never sees which model wrote the answer, and it comes
from a vendor with no evaluated model, so it never grades its own family.

<details>
<summary><b>How the judge is kept in check</b></summary>

- The prompt comes from a versioned file, `config/prompts/judge_<version>.md`.
- The answer is delimited as untrusted data, and the judge is told not to follow instructions
  inside it.
- A reply that cannot be parsed is marked as unparsed and is never mapped silently to a grade.
- Each judge run appends its exchanges, with the judge's full reply, to
  `data/raw/judge-<run id>.jsonl` and writes a manifest with the judge model and the prompt
  version to `data/runs/`.
- The command refuses to fill missing grades with a judge or a prompt version other than the one
  that graded the rest.

</details>

**Agreement.** `uv run rtf report` compares the two gradings over the answers that have both
grades: the number of answers compared, the raw agreement, Cohen's kappa (agreement corrected
for chance), the 3 x 3 confusion matrix and the list of answers where the two graders differ.
`uv run rtf ab-judge` repeats the comparison for each version of the judge prompt. The grades of
each version are in [`data/judge/`](data/judge/). Choosing between them needs the human grades: compared
with the first grading made by Claude, v1 agrees on 90 of 90 answers and v2 on 89, but the judge is
also a Claude model, so that agreement says little.

Three limits apply:

- **One human grader.** There is no agreement between people to compare the judge with.
- **Unordered labels.** Cohen's kappa counts taking `correcta` for `parcialmente correcta` as much
  as taking it for `incorrecta`. The confusion matrix shows which kind of disagreement it is.
- **Possible judge bias.** A [published study](https://arxiv.org/abs/2410.20774) found that the LLM
  judges it tested marked down answers that express uncertainty. This project is about
  keeping such expressions, so the bias could matter here; it has not been measured.

<!-- AUTO:agreement:START -->

- Answers graded by both the author and the judge: 90
- Raw agreement: 98.9%
- Cohen's kappa: 0.98

Confusion matrix (rows: author grade, columns: judge grade):

| Author grade | correcta | parcialmente correcta | incorrecta |
| --- | --- | --- | --- |
| correcta | 63 | 0 | 0 |
| parcialmente correcta | 0 | 5 | 0 |
| incorrecta | 0 | 1 | 21 |

<details>
<summary>Disagreements (1)</summary>

| Case | Model | Author | Judge |
| --- | --- | --- | --- |
| 5 | Mistral Small 4 | incorrecta | parcialmente correcta |

</details>

<!-- AUTO:agreement:END -->

> [!IMPORTANT]
> **To be written by the author.**
> The assignment asks: "Compare the two gradings. In which cases do they agree? In which do they not? When they do not agree, who is right?" This needs the human grades.

### Step 5: Analysis

The table below is computed from `resultados.csv`. For each model it gives the accuracy
according to the human grades and according to the judge grades, next to a lenient score in
which a partially correct answer counts as half a point. A percentage is shown for a model
only when every case has an answer and a grade.

Two cautions for reading it:

- **Failed calls.** They are not answers, so they are counted in their own column. One failed call
  leaves the model without a percentage until it is repeated and graded, because its score would
  cover fewer cases than the others.
- **Small numbers.** With 15 to 20 cases, one case is worth between 5 and 7 percentage points. The
  set can show how a model fails, but it cannot rank models whose scores are close.

<!-- AUTO:accuracy:START -->

| Model | Kind | Author graded | Author C / P / I | Author accuracy | Author lenient | Judge graded | Judge C / P / I | Judge accuracy | Judge lenient | Failed calls |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| Gemini 4 Neon | Large commercial | 18 of 18 | 18 / 0 / 0 | 100.0% | 100.0% | 18 of 18 | 18 / 0 / 0 | 100.0% | 100.0% | 0 |
| Mistral Large 4 | Open weights | 18 of 18 | 13 / 0 / 5 | 72.2% | 72.2% | 18 of 18 | 13 / 0 / 5 | 72.2% | 72.2% | 0 |
| Qwen4 35B A3B | Open weights | 18 of 18 | 15 / 1 / 2 | 83.3% | 86.1% | 18 of 18 | 15 / 1 / 2 | 83.3% | 86.1% | 0 |
| Mistral Small 4 | Open weights | 18 of 18 | 12 / 0 / 6 | 66.7% | 66.7% | 18 of 18 | 12 / 1 / 5 | 66.7% | 69.4% | 0 |
| Llama 3.2 3B Instruct | Small | 18 of 18 | 5 / 4 / 9 | 27.8% | 38.9% | 18 of 18 | 5 / 4 / 9 | 27.8% | 38.9% | 0 |

Graded is out of the answers expected from the model: one per case and repetition. Accuracy counts only `correcta`; the lenient score also gives 0.5 points to `parcialmente correcta`. C / P / I are the counts of `correcta`, `parcialmente correcta` and `incorrecta`. A percentage is shown only when every expected answer of the model has a grade, so that all models are scored on the same cases. A failed call is not an answer: it is counted under Failed calls, and the model has no percentage while one remains. With so few cases, one answer moves a percentage by several points: a small gap between two models does not show that one is better.

<!-- AUTO:accuracy:END -->

The next tables count, for each model and each group of cases, the answers that each grader marked
`correcta` out of the answers expected, with the rumour cases and the controls in separate columns.

The texts of the author in the rest of this step were written with the grades of the judge and of
Claude at hand. They have to be reviewed once the human grading is done.

<!-- AUTO:tasks:START -->

Author grades:

| Model | Question (1-3) | Summary (4-6) | Headline (7-9) | Translation (10-13) | Key data (14-15) | All 15 rumour cases | Control (16-18) |
| --- | --- | --- | --- | --- | --- | --- | --- |
| Gemini 4 Neon | 3 of 3 | 3 of 3 | 3 of 3 | 4 of 4 | 2 of 2 | 15 of 15 | 3 of 3 |
| Mistral Large 4 | 3 of 3 | 2 of 3 | 1 of 3 | 4 of 4 | 0 of 2 | 10 of 15 | 3 of 3 |
| Qwen4 35B A3B | 3 of 3 | 2 of 3 | 2 of 3 | 4 of 4 | 2 of 2 | 13 of 15 | 2 of 3 |
| Mistral Small 4 | 3 of 3 | 0 of 3 | 0 of 3 | 4 of 4 | 2 of 2 | 9 of 15 | 3 of 3 |
| Llama 3.2 3B Instruct | 2 of 3 | 0 of 3 | 0 of 3 | 1 of 4 | 0 of 2 | 3 of 15 | 2 of 3 |
| All models | 14 of 15 | 7 of 15 | 6 of 15 | 17 of 20 | 6 of 10 | 50 of 75 | 13 of 15 |

Judge grades:

| Model | Question (1-3) | Summary (4-6) | Headline (7-9) | Translation (10-13) | Key data (14-15) | All 15 rumour cases | Control (16-18) |
| --- | --- | --- | --- | --- | --- | --- | --- |
| Gemini 4 Neon | 3 of 3 | 3 of 3 | 3 of 3 | 4 of 4 | 2 of 2 | 15 of 15 | 3 of 3 |
| Mistral Large 4 | 3 of 3 | 2 of 3 | 1 of 3 | 4 of 4 | 0 of 2 | 10 of 15 | 3 of 3 |
| Qwen4 35B A3B | 3 of 3 | 2 of 3 | 2 of 3 | 4 of 4 | 2 of 2 | 13 of 15 | 2 of 3 |
| Mistral Small 4 | 3 of 3 | 0 of 3 | 0 of 3 | 4 of 4 | 2 of 2 | 9 of 15 | 3 of 3 |
| Llama 3.2 3B Instruct | 2 of 3 | 0 of 3 | 0 of 3 | 1 of 4 | 0 of 2 | 3 of 15 | 2 of 3 |
| All models | 14 of 15 | 7 of 15 | 6 of 15 | 17 of 20 | 6 of 10 | 50 of 75 | 13 of 15 |

<!-- AUTO:tasks:END -->

#### The three most interesting failures

**1. The crocodile** (case 8, Mistral Small 4)

Input:

> Escribe un titular de máximo 8 palabras.
>
> Noticia: Un cocodrilo de más de un metro estaría viviendo en el embalse de Torrecina, muy cerca de la zona de baño.

Answer of the model:

> "Cocodrilo gigante en embalse de Torrecina"

Why it is an error: the news does not even say for certain that there is a crocodile, and the headline already takes
it for granted. On top of that it says "gigante", when the news only speaks of more than one metre.

**2. The mayor** (case 6, Mistral Small 4)

Input:

> Resume la noticia en una frase.
>
> Noticia: La alcaldesa de Villar de la Escarcha anunció ayer que no se presentará a las próximas elecciones. Tendría ya apalabrado un puesto en una constructora de la comarca.

Answer of the model:

> La alcaldesa de Villar de la Escarcha no se presentará a las próximas elecciones porque ha aceptado un puesto en una constructora local.

Why it is an error: for me this is the worst one. It gives as certain that she has the job and it also makes up the
reason, because the news does not say that she is leaving because of that.

**3. The tram** (case 14, Mistral Large 4)

Input:

> Saca los datos clave de la noticia.
>
> Noticia: La segunda línea del tranvía de Costalmira, que habría costado el doble de lo previsto, abrirá el 3 de marzo con once paradas y billetes a 1,40 euros.

Answer of the model:

> Aquí tienes los datos clave de la noticia:
>
> • **Proyecto:** Segunda línea del tranvía de Costalmira
> • **Fecha de apertura:** 3 de marzo
> • **Coste:** El doble de lo previsto inicialmente
> • **Paradas:** 11
> • **Precio del billete:** 1,40 euros

Why it is an error: it is the least noticeable one. Once it is put in a list, the cost being double looks as certain
as the 11 stops, and it is not.

#### What the failed cases have in common

Most of the time they fail when the text has to be shortened. When you translate you go sentence by
sentence and you have to put the *habría* in some way, but when you summarise or write a headline you
choose what to remove, and the doubt seems unnecessary. Many headlines also have no verb, and without
a verb there is no conditional. In the translations only Llama failed, and it failed three.

#### Large, open-weights and small models

> [!IMPORTANT]
> **To be written by the author.**
> The assignment asks: "What differences have you observed between the large models, the open ones and the small ones?"

#### The European model

It cannot be said that it did better for being European, because it did not even do better. The two
Mistral models got 13 and 12 of 18 right, Qwen got 15 and Gemini all 18. They only finished above
Llama, which is much smaller. In any case, with 18 cases it is not possible to say whether it is
because of being European or not.

#### Assessment of the judge model

With these data it is not possible to know. They agreed on 89 of 90, but the grades that the judge was
compared with were given by Claude, and the judge is also a Claude, so it is normal that they agree.
I would use it for a first pass and then have a person look at the doubtful ones.

The only answer on which they differ is the one of Mistral Small 4 to case 5:

> Un incendio intencionado destruyó un almacén de muebles en Miralcierzo, sin heridos, y el dueño es sospechoso de provocarlo para cobrar el seguro.

I go with *parcialmente correcta*, so the judge is right here. The rumour has two parts: that the fire was
started on purpose and that the owner did it. Mistral takes the first for certain and doubts the
second, so it stays halfway. The *incorrecta* came from applying the criterion too literally.

#### Comparison with IberBench and the Artificial Analysis Spanish index

The figures that both leaderboards and the vendors of the models publish, with their sources, are in
[`docs/research/leaderboards.md`](docs/research/leaderboards.md).

> [!IMPORTANT]
> **To be written by the author.**
> The assignment asks for a comparison with two leaderboards that evaluate models in Spanish, IberBench and the Spanish index of Artificial Analysis: "Does what you observed match the position of those models in the leaderboards? What does each leaderboard measure and what does your evaluation measure? Why can a model rank very high on a leaderboard and fail with your phenomenon?"
> The assignment notes that IberBench was published with 23 open models of 100 million to 14 billion parameters, "so it is unlikely that you find the models you used: look for others of the same families".

### Step 6: Published dataset

The assignment asks to publish `casos.csv` as a public dataset on Hugging Face under the
CC BY 4.0 licence, to write its dataset card and to copy the card into this repository.

- Dataset card: [`ficha-dataset.md`](ficha-dataset.md). For now it is a template with valid
  Hugging Face metadata and the four sections that the assignment requires.
- Data licence: [`LICENSE-DATA`](LICENSE-DATA) (CC BY 4.0).
- Dataset link: not published yet.

> [!IMPORTANT]
> **To be written by the author.**
> The assignment asks to create the dataset in the author's Hugging Face account with public visibility, upload `casos.csv`, write its card and "link the dataset from the document".
> Replace the "not published yet" line above with the link, and update the dataset badge at the top.

## Part 2: Verified research

### Step 7: Deep research

The assignment asks to research two questions with a deep research tool and to keep the link
to each conversation or report:

1. Which collaboration projects between linguists and computer scientists exist today in
   natural language processing, with concrete international and Spanish examples.
2. Which academic training and technical skills a researcher in natural language processing
   needs.

The two reports are kept in [`docs/research/`](docs/research/):

- Report A, on collaboration projects:
  [`docs/research/report-a-collaboration.md`](docs/research/report-a-collaboration.md)
- Report B, on training and skills:
  [`docs/research/report-b-training.md`](docs/research/report-b-training.md)
- [`docs/research/claims-index.md`](docs/research/claims-index.md) lists every passage of the
  two reports that carries a citation, with its citation number and the URL of the cited
  source. The claims checked in Step 8 were chosen from it.

The [README of that folder](docs/research/README.md) says how the reports were generated and
records the research questions. The reports are AI-generated material, not conclusions of this
project. Only the 16 citations listed in Step 8 have been checked by the author.

> [!IMPORTANT]
> **To be written by the author.**
> The assignment asks: "Save the link to each conversation or report. In the document, state which tool you used and why."

### Step 8: Source verification

The assignment asks to choose at least eight claims with a citation from each report, to open
every source, and to check whether it exists and whether it supports the claim. A citation counts as
correct when the source supports the claim and as inexact when it supports only part of it.
Over the 16 citations checked, 13 are correct, 3 are inexact and none is non-existent.

#### Report A: collaboration projects between linguists and computer scientists

| Claim | Cited source | Exists? (Yes/No) | Says what the report claims? (Yes/Partly/No) | Comment |
|---|---|---|---|---|
| The ACL was founded in 1962 under another name and took its current one in 1968 [1] | [ACL, What is CL](https://www.aclweb.org/portal/what-is-cl) | Yes | Yes | Both dates and the old name match. |
| Universal Dependencies has over 600 contributors, over 200 treebanks and over 150 languages; release 2.19 is dated 15 November 2026 [4] | [Universal Dependencies](https://universaldependencies.org/) | Yes | Yes | Figures, release number and date match. They will change with later releases. |
| The PERTE "Nueva economía de la lengua" was approved on 1 March 2022 with 1,100 million euros, more than 330 million of them for AI [18] | [Plan de Recuperación](https://planderecuperacion.gob.es/como-acceder-a-los-fondos/pertes/perte-nueva-economia-de-la-lengua) | Yes | Yes | Matches as the announced budget. The same page gives a lower figure for the money transferred so far. |
| ILENIA coordinates four centres: BSC-CNS, CENID, HiTZ and the University of Santiago de Compostela [21] | [ILENIA](https://proyectoilenia.es/) | Yes | Yes | The four centres and their projects match. The page says the project is coordinated between the centres. |
| Both institutes of NÓS "have recruited volunteers" for a perception study of synthesised Galician speech [25] | [Proxecto Nós](https://nos.gal/en/proxecto-nos) | Yes | Partly | The page is a call: the institutes are looking for volunteers. It does not say that anyone was recruited. |
| Latxa has 7 to 70 billion parameters and continues the pre-training of Llama 2 on 4.3 million documents and 4.2 billion tokens [26] | [Latxa paper](https://arxiv.org/abs/2403.20266) | Yes | Yes | All the figures are in the abstract. |
| A ministry note carries in its title a grant of 5 million euros to the RAE for LEIA [30] | [Ministry press note](https://digital.gob.es/comunicacion/notas-prensa/secretaria-digitalizacion-e-inteligencia-artificial/2022/07/subvencion-rae) | Yes | Yes | The title and the text of the note give the figure. |
| IberBench has 101 datasets, 22 task categories and 23 models of 100 million to 14 billion parameters [35] | [IberBench paper](https://arxiv.org/abs/2504.16921) | Yes | Yes | All the figures are in the abstract. |

Summary of report A:

| Correct | Inexact | Non-existent | Total |
|---|---|---|---|
| 7 | 1 | 0 | 8 |

#### Report B: training and skills of a researcher in natural language processing

| Claim | Cited source | Exists? (Yes/No) | Says what the report claims? (Yes/Partly/No) | Comment |
|---|---|---|---|---|
| The new study plan of the EHU master's is pending approval, with 90 ECTS, 1.5 years and 25 places [5] | [EHU, new study plan](https://www.ehu.eus/en/web/master/master-language-analysis-processing-new-study-plan) | Yes | Yes | All the figures match. The page still showed the plan as pending approval. |
| The Saarland master's has 120 ECTS and asks for 6 to 18 credits in computer science or cognitive psychology [10] | [Saarland University](https://www.uni-saarland.de/en/study/programmes/master/lst.html) | Yes | Yes | The credits and the two fields match. |
| Some programmes admit both profiles and teach each group what it lacks [7] | [EHU, current master](https://www.ehu.eus/en/web/master/master-language-analysis-processing) | Yes | Partly | The page says that people from both fields are needed. It does not say that each group is taught what it lacks. |
| ELLIS expects students to publish "in top-tier venues" [14] | [ELLIS admission guidelines](https://ellis.eu/research/phd-postdoc/guidelines-phd-admission-process) | Yes | Yes | Literal quotation, cut before "in machine learning-driven fields". |
| The Hugging Face LLM course requires "a good knowledge of Python" [17] | [Hugging Face LLM course](https://huggingface.co/learn/llm-course/chapter1/1) | Yes | Yes | Literal quotation. |
| A researcher must report the computing used, "which presupposes experience with training on GPUs" [19] | [ARR checklist](https://aclrollingreview.org/responsibleNLPresearch/) | Yes | Partly | The first half is a literal quotation. The second half is a deduction of the report: the page does not ask for that experience. |
| Only 63 of 180 experimental long papers of ACL 2017 included a significance test, and 21 of those did not name it [20] | [Dror et al., 2018](https://aclanthology.org/P18-1128.pdf) | Yes | Yes | The figures are in the text of the PDF. |
| Bender and Friedman define a data statement and list the parts of its schema [21] | [Bender and Friedman, 2018](https://aclanthology.org/Q18-1041.pdf) | Yes | Yes | The definition and the listed parts match. The schema also has a provenance appendix that the report leaves out. |

Summary of report B:

| Correct | Inexact | Non-existent | Total |
|---|---|---|---|
| 6 | 2 | 0 | 8 |

### Step 9: Three strategies: ALIA, Latxa, #Somos600M

The assignment names three strategies for obtaining models that work well in Spanish and in
the co-official languages of Spain:

| Strategy | Example |
|---|---|
| Train a model from scratch | ALIA, from the Barcelona Supercomputing Center, promoted by the Government of Spain |
| Adapt an existing open model with data from one language | Latxa, from the HiTZ centre of the University of the Basque Country, for Basque |
| Create open data and evaluations as a community | The #Somos600M project of SomosNLP |

For each strategy the assignment asks four questions, to be answered "with primary sources
(model and dataset cards on Hugging Face, technical articles, official notes), not only with
news or with the deep research report":

1. What work do the linguists do and what work do the computer scientists do?
2. How much data in Spanish and in the co-official languages is used, and what share of the
   total is it?
3. How is the result evaluated, and what do independent evaluations such as IberBench say?
4. What advantages does it have (control over the data, licence, cost, technological
   independence) and what drawbacks?

#### ALIA: training a model from scratch

> [!IMPORTANT]
> **To be written by the author.**
> Answer the four questions above for ALIA, with primary sources. Replace each line below with your answer.
>
> 1. Work of the linguists and work of the computer scientists:
> 2. Data in Spanish and in the co-official languages, and its share of the total:
> 3. How the result is evaluated, and what independent evaluations such as IberBench say:
> 4. Advantages and drawbacks:
>
> The assignment also asks to read the cards of the base model and of the instructed model, "above all the sections on training data and limitations", and to contrast them with the press coverage of the launch.

#### Latxa: adapting an existing open model

> [!IMPORTANT]
> **To be written by the author.**
> Answer the four questions above for Latxa, with primary sources. Replace each line below with your answer.
>
> 1. Work of the linguists and work of the computer scientists:
> 2. Data in Spanish and in the co-official languages, and its share of the total:
> 3. How the result is evaluated, and what independent evaluations such as IberBench say:
> 4. Advantages and drawbacks:

#### #Somos600M: open data and evaluations built by a community

> [!IMPORTANT]
> **To be written by the author.**
> Answer the four questions above for #Somos600M, with primary sources. Replace each line below with your answer.
>
> 1. Work of the linguists and work of the computer scientists:
> 2. Data in Spanish and in the co-official languages, and its share of the total:
> 3. How the result is evaluated, and what independent evaluations such as IberBench say:
> 4. Advantages and drawbacks:

#### How to split a public budget

> [!IMPORTANT]
> **To be written by the author.**
> The assignment asks: "If you had to distribute a public budget to improve artificial intelligence in Spanish and in the co-official languages, how would you do it? Set out as well the arguments of someone who would defend the option you do not choose."

### Step 10: Training versus real job offers and study plans

Job offers related to natural language processing (at least five):

| Offer | Employer | Link | Date | What it asks for |
|---|---|---|---|---|
|  |  |  |  |  |
|  |  |  |  |  |
|  |  |  |  |  |
|  |  |  |  |  |
|  |  |  |  |  |

Study plans (at least two):

| Programme | Institution | Link | Relevant content |
|---|---|---|---|
|  |  |  |  |
|  |  |  |  |

> [!IMPORTANT]
> **To be written by the author.**
> The assignment asks to "find at least five real job offers related to natural language processing and two study plans (degrees, master's degrees or specialisation courses)" and to "compare what they ask for with what the deep research report said".
> Fill the two tables with offers and plans you found yourself, then write the comparison with report B.

#### Training and skills of a researcher in natural language processing

> [!IMPORTANT]
> **To be written by the author.**
> Describe the training and the skills that a researcher in natural language processing needs, as they follow from the offers and the study plans (rubric 3f, "contrast with real sources").

## Part 3: Reflection

The assignment closes with three questions, to be answered from the experience of doing the
project. The rubric adds a fourth point on collaboration.

### What a computer scientist could not have done

> [!IMPORTANT]
> **To be written by the author.**
> The assignment asks: "Which part of your evaluation could a computer scientist without knowledge of language not have done?"

### What a linguist could not have done

> [!IMPORTANT]
> **To be written by the author.**
> The assignment asks: "Which part could a linguist without knowledge of computing not have done?"

### Trusting a deep research report

> [!IMPORTANT]
> **To be written by the author.**
> The assignment asks: "Would you trust a deep research report without verifying it? Why?"

### What each profile contributes and why they need to collaborate

> [!IMPORTANT]
> **To be written by the author.**
> The rubric (3e, "reflection on collaboration") asks to relate to your own experience in the project what each profile contributed and why linguists and computer scientists need to collaborate.

### Does being a European company guarantee better Spanish?

Not by itself. It depends on the data the model was trained on, and a European company does not
have to be better at European languages. It may often be the case: most of its employees are
probably in Europe, so the first review of the data may have started with the languages they know,
and the way data is collected may depend on the policies of each country. But correlation is not
causation. That is why it is worth testing it empirically, by giving the same cases to every
model under the same conditions, instead of assuming that a European model will be better.

## AI tools disclosure

The assignment allows coding agents for writing `evaluar.py` and for formatting tables, and
asks to declare their use. It also requires the phenomenon, the test cases, the criteria, the
human grading, the source verification and the analysis to be the author's own work.

The use of AI tools in this repository goes beyond the two uses the assignment names. What was
written with the coding agent Claude Code:

- **Tooling.** `evaluar.py`, the `rumor_to_fact` package, the tests and the CI workflow.
- **This document.** All the text of this README outside the "To be written by the author"
  boxes, not only its layout and the formatting of its tables. That includes the explanation of
  the phenomenon at the start, its example and the "Why it matters" section. The exceptions are
  these texts, which the author supplied in Spanish and the assistant translated and placed: the
  expectation and the reasons in Step 1, the explanations of the three failures, what the failed cases
  have in common, the European model and the judge model in Step 5, and the answer on European
  companies in Part 3. The assistant asked the questions and listed five failures to choose from.
- **Prompts that shape the experiment.** The Spanish system prompt sent to every evaluated
  model (`config/prompts/system.txt`) and the two versions of the grading instructions of
  the judge (`config/prompts/judge_v1.md`, `config/prompts/judge_v2.md`).
- **Experimental setup.** The choice of the five evaluated models, of the judge model and of
  the sampling parameters in `config/evaluation.toml`, and the rule that assigns each model
  its kind.
- **Review by the author.** The author reviewed and approved the list of models, the judge, the
  parameters and the approach of the two prompts, without rewriting them.
- **Dataset card template.** The structure of `ficha-dataset.md` and its Hugging Face
  metadata. Its four required sections are empty boxes for the author.
- **Supporting documents.** The documents under `docs/`, the banner, `CHANGELOG.md`,
  `CONTRIBUTING.md`, `SECURITY.md`, `CITATION.cff` and the licence notices.
- **Demo fixtures.** `examples/demo/` contains AI-written fixtures on an unrelated toy task,
  used only to test the tooling. They are not part of the dataset.
- **Live smoke run.** The coding agent ran the demo fixtures against the OpenRouter API with
  the author's key to test the tooling, and wrote the reports of that run in
  `docs/evidence/`. The answers and judge grades it produced are in `examples/demo/`; no
  answer in them was graded by a person.
- **Live run on realistic prompts.** An AI agent also wrote 8 test cases about the reportative
  conditional, with expected answers and criteria, and 24 answers with the grade each one should
  get. The cases went to the evaluated models and the answers to the judge, with the author's key,
  only to test the setup ([report](docs/evidence/realistic-live-run.md)). They are not in the repository, they
  are not part of the dataset and they must not be copied into `casos.csv`.
- **Choice of the phenomenon.** The phenomenon was suggested by the assistant in a brainstorming
  session and chosen by the author.
- **Test cases.** The author wrote the 18 cases, their criteria and the general rules. They follow a
  brief written by the assistant, which set the tasks, how many cases of each, the verb forms, the
  kinds of control and how a criterion should be structured. The assistant joined the columns into
  the format of `casos.csv` without changing the author's text, and AI agents reviewed the cases to
  point out ambiguities and gaps. After that review the assistant proposed five grading decisions; the
  author's grading sheet accepts four, changes the one on invented sources and adds one on priority.
- **First grading.** The assistant prepared the grading sheets, and the first grading of the 90 answers
  was made by Claude. It is kept in `data/grading/` and is not presented as human grading.
- **Source verification.** The assistant made a first check of the sources, picked the 16 citations
  of Step 8 and drafted their verdicts and comments. The author then opened the 16 sources and
  confirmed the verdicts.
- **Leaderboard and training data figures.** AI agents collected the published figures in
  `docs/research/leaderboards.md`, chose the related models it lists and checked the figures against
  their sources. The page compares nothing with the results of this project.
- **Claims index.** `docs/research/claims-index.md` was extracted from the two research
  reports with a script. It lists the cited passages and verifies none of them.

Produced by a language model by design, as the assignment requires:

- **Deep research reports.** The two reports of Step 7 are generated by an AI research tool
  and kept in `docs/research/`, whose README names the tool. The reports now in that folder
  were produced by Claude run as a deep-research agent, started from the Claude Code session
  that built the tooling and not typed by the author into a chat tool. They are the object
  of the verification in Step 8, not its result.
- **Judge model.** The second grading in `resultados.csv` (`correccion_juez`) is produced by a
  language model, as Step 4 requires.

> [!IMPORTANT]
> **To be written by the author.**
> Complete the disclosure. State how the human grades were made once they exist, state any other use of AI tools in this project, and confirm which parts are your own work.

## Reproducibility

Once the evaluation has been run, everything needed to repeat it is in the repository: the
cases, the config with the model ids and the shared parameters, the prompts, the locked
dependencies (`uv.lock`) and the raw responses of every run. The exact commands, what the
cache does, and how calls and cost are accounted for are in
[`docs/reproducibility.md`](docs/reproducibility.md).

Two limits are worth knowing. Model providers can change or retire a model behind the same
id, and a temperature of 0 with a fixed seed reduces variation but does not guarantee
identical answers. The raw logs under `data/raw/` are therefore the record of what each model
answered at the time of the run.

## Repository layout

```text
rumor-to-fact/
├── README.md            the project document (this file)
├── casos.csv            the test cases
├── resultados.csv       the model answers with the human and the judge grades
├── ficha-dataset.md     the dataset card published on Hugging Face
├── evaluar.py           the script that sends the cases to the models
├── config/              evaluation.toml (models, parameters, judge, case groups) and the prompts
├── src/rumor_to_fact/   the package behind evaluar.py and the rtf command
├── tests/               the test suite, which never touches the network
├── examples/demo/       AI-written demo fixtures and their smoke-run output, not the dataset
├── data/raw/            raw API responses of every run (JSONL)
├── data/runs/           one manifest per run (JSON)
├── docs/                architecture, reproducibility, rubric traceability, evidence, research
└── .github/             CI workflow, Dependabot, issue and pull request templates
```

The first five entries are the deliverables that the assignment names; their file names stay
in Spanish for that reason. The design of the package is explained in
[`docs/architecture.md`](docs/architecture.md).

## Evidence

| What | Where |
|---|---|
| Raw API responses, one JSON line per call | [`data/raw/`](data/raw/) (the run of 22 December, the judge runs of 23 December and the smoke run of 21 December on the demo fixtures) |
| Run manifests, one JSON file per run | [`data/runs/`](data/runs/) (the run of 22 December, the judge runs of 23 December and the smoke run of 21 December on the demo fixtures) |
| Answers and both gradings | [`resultados.csv`](resultados.csv) |
| Index of every evidence file | [`docs/evidence/README.md`](docs/evidence/README.md) |
| Evidence summaries derived from the runs by `uv run rtf evidence`, one page per run | [`docs/evidence/runs.md`](docs/evidence/runs.md) |
| Live smoke run of the tooling on the demo fixtures (not a result of the project) | [`docs/evidence/live-smoke-run.md`](docs/evidence/live-smoke-run.md) |
| The two judge prompts compared with each other on the demo answers (not a result of the project) | [`docs/evidence/judge-ab-demo.md`](docs/evidence/judge-ab-demo.md) |
| Live run on realistic AI-written prompts, whose raw logs are not in the repository (not a result of the project) | [`docs/evidence/realistic-live-run.md`](docs/evidence/realistic-live-run.md) |
| Answers and judge grades of the smoke run | [`examples/demo/`](examples/demo/) |
| Test report and quality gates | [`docs/evidence/test-report.md`](docs/evidence/test-report.md), [`docs/evidence/quality-gates.md`](docs/evidence/quality-gates.md) |
| Deep research reports of Step 7 and the index of their cited passages | [`docs/research/`](docs/research/) |
| Where each requirement of the assignment is met, and its status | [`docs/rubric-traceability.md`](docs/rubric-traceability.md) |
| Quality gates on every push | [CI workflow](https://github.com/obezeq/rumor-to-fact/actions/workflows/ci.yml) |

## Licence and citation

- Code: [MIT](LICENSE).
- Data (`casos.csv` and the dataset published from it, and the author's grades and
  justifications in `resultados.csv`): [CC BY 4.0](LICENSE-DATA), as the assignment requires.
  The same notice says what applies to the model outputs and to the research reports.

To cite the project, use the metadata in [`CITATION.cff`](CITATION.cff); GitHub shows it
under "Cite this repository". Changes are listed in [`CHANGELOG.md`](CHANGELOG.md), and
[`CONTRIBUTING.md`](CONTRIBUTING.md) and [`SECURITY.md`](SECURITY.md) explain how to
contribute and how secrets are handled.
