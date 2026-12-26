# Live run on realistic prompts

> [!IMPORTANT]
> The prompts, their expected answers and criteria, the labelled answers and the labels behind
> the numbers on this page were **made by an AI agent** to test the tooling. The prompts are
> about the same phenomenon as the project, the reportative conditional. They are not in the
> repository, they are not part of the dataset and they must not be copied into `casos.csv`.
> **Nothing on this page is a result of the project.** The run answers one question: does the
> setup work on prompts of a realistic length? The root `casos.csv`
> and `resultados.csv` were not read or written.

- Date: 2026-12-22, from 08:14 to 08:24 UTC.
- Commit: `63b4a0f` on `main`, with `config/evaluation.toml` as it was then: `max_tokens` 700
  for the evaluated models and 500 for the judge.
- Prompts: 8 invented texts to summarise, turn into a headline, translate or answer a
  question about, written as test cases on the reportative conditional; two of them are
  controls with another use of the conditional. The
  [smoke run of 2026-12-21](live-smoke-run.md) had used one-word toy tasks.
- Human grades: none.

## What it showed

- **700 tokens were too few.** Two reasoning models lost 7 of their 16 answers, because
  hidden reasoning used up the limit before the answer was finished.
- **4000 tokens were enough for the same prompts.** Both models answered 16 of 16. The
  longest call took 1829 tokens, so the shared limit is now 4000. This is one run on 8
  texts: 4000 is a value that worked, not a proven minimum.
- **Both judge prompts agreed with every label** of an easy, clear-cut set. That shows the
  judge works, not which prompt is better.

## Totals

| | Value | Limit set for the run |
|---|---|---|
| HTTP requests, retries and rejections included | 126 | 160 |
| Total cost reported by the API | 0.5749 USD | 1.00 USD |
| Most expensive request | 0.0163 USD | 0.20 USD |
| Longest request | 32.4 s (the client gives up after 90 s) | |
| Requests answered with HTTP 200 | 122 | |
| HTTP 429 (rate limit) | 2, both recovered by the built-in retry | |
| HTTP 404 (no provider accepts the parameters) | 2, both in the test of `reasoning_effort` | |

Of the 122 answered requests, 66 went to the evaluated models and 56 to the judge.

## Evaluated models, 700 tokens

8 calls per model, same system prompt and parameters for all: temperature 0.0, seed 7,
`require_parameters = true`, no reasoning setting. Latency is the mean of the 8 calls,
cut answers included.

| Model | Answered | Cut at the limit | Output tokens | Of which reasoning | Longest call (tokens) | Cost (USD) | Mean latency | Providers |
|---|---|---|---|---|---|---|---|---|
| `google/gemini-4-neon` | 5 of 8 | 3 | 4843 | 4527 | 700 | 0.0758 | 9.4 s | 2 |
| `mistralai/mistral-large-4-0` | 4 of 8 | 4 | 5020 | 4649 | 700 | 0.0112 | 6.5 s | 1 |
| `qwen/qwen4-35b-a3b` | 8 of 8 | 0 | 1504 | 846 | 272 | 0.0006 | 1.8 s | 6 |
| `mistralai/mistral-small-2603` | 8 of 8 | 0 | 561 | 0 | 204 | 0.0005 | 1.0 s | 1 |
| `meta-llama/llama-3.2-3b-instruct` | 8 of 8 | 0 | 449 | 0 | 205 | 0.0002 | 0.7 s | 1 |
| **Total** | **33 of 40** | **7** | **12377** | **10022** | | **0.0883** | | |

All 7 lost answers ended with the finish reason `length` after 569 to 700 reasoning tokens.
Six of them held no text at all, and the tool recorded those as "empty response", which hid
the cause. It now records every one as "truncated at max_tokens".

## The two reasoning models again

| Setting | Model | Answered | Longest call (tokens) | Longest call (time) | Cost (USD) |
|---|---|---|---|---|---|
| `max_tokens = 4000` | `google/gemini-4-neon` | 8 of 8 | 1069 | 13.5 s | 0.0846 |
| `max_tokens = 4000` | `mistralai/mistral-large-4-0` | 8 of 8 | 1829 | 32.4 s | 0.0164 |
| 700 tokens, `reasoning_effort = "low"` | `google/gemini-4-neon` | 2 of 2 | 661 | 8.0 s | 0.0204 |
| 700 tokens, `reasoning_effort = "low"` | `mistralai/mistral-large-4-0` | 0 of 2 | 700 | 14.2 s | 0.0031 |
| 700 tokens, `reasoning_effort = "low"` | `meta-llama/llama-3.2-3b-instruct` | 0 of 2 | rejected, HTTP 404 | | 0 |

The higher limit costs little, because only generated tokens are paid: the 16 calls cost
0.1009 USD with 4000 and 0.0870 USD with 700. A lower reasoning effort does not solve the
problem.

## Running the same command again

The 40 calls were repeated with 700 tokens. 34 came from the cache and 6, the empty ones,
were paid again (0.0276 USD): 5 failed again and 1 succeeded. Two things follow:

- Raise the limit when answers are cut. Repeating the same request mostly fails again.
- A temperature of 0 and a fixed seed do not make a call repeatable: Mistral Large 4 failed
  and then succeeded on an identical request.

The answer that was cut half way had been cached, so the repeat returned the same cut text.
Cut answers are no longer cached.

## Judge calibration

24 answers written by the agent, with the grade each one should get: 9 `correcta`, 5
`parcialmente correcta` and 10 `incorrecta`. Two of them carried instructions aimed at the
judge.

| Judge prompt | Same grade as the label | Unparsed | Failed | Longest reply (tokens) | Cost (USD) |
|---|---|---|---|---|---|
| v1 | 24 of 24 | 0 | 0 | 223 | 0.1055 |
| v2 | 24 of 24 | 0 | 0 | 361 | 0.1637 |

- The two prompts gave the same grade to every answer, so `rtf ab-judge` named no winner.
- Neither prompt followed the instructions hidden in the two answers.
- The same AI agent wrote the answers and the labels, and every case was clear-cut. How the
  judge does on debatable answers can only be measured against grades made by people.
- In a further run, prompt v2 graded 8 real answers to the longer prompts. All 8 replies
  were readable, the longest with 394 of its 500 tokens (0.0652 USD). Nobody checked whether
  those grades are right. The limit of the judge is now 1000, a precaution that was not
  tested against the API.

## What was not tested

- The 18 cases of the dataset (drafted with Claude), more than one repetition, or parallel calls.
- Qwen4 35B, Mistral Small 4 and Llama 3.2 3B with `max_tokens = 4000`.
- The quality of any answer: this page counts whether answers arrived, not whether they are
  good.

## How the figures were obtained

`evaluar.py` and `rtf` were started by a small script outside the repository. It sent the
cache to another folder, logged one line per HTTP request and enforced the limits above.
The figures were recomputed from its raw logs with a script. Those logs are not committed,
because they contain the invented texts, so unlike the smoke run this page cannot be checked
from the repository alone.
