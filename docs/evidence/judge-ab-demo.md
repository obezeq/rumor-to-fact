# Judge prompt v1 and v2 on the demo answers

> [!IMPORTANT]
> This page compares the two judge prompt variants **with each other**, on the answers to
> the AI-written demo fixtures. It is not the A/B test of the project, which asks which variant
> agrees more with the author grades. When this page was written, on 21 December 2026, no answer
> had an author grade; the [update at the end](#the-real-ab-test) says where that test is and that Claude
> proposed the grades it uses. The demo answers still have no author grade, so nothing here says
> which prompt is better.

## What was compared

- Answers: the 25 answers of run `20261221T010307Z-5cee` (5 toy cases, 5 models), described in
  [`live-smoke-run.md`](live-smoke-run.md).
- Judge: `anthropic/claude-sonnet-5.5`, temperature 0.0, max_tokens 500, the same user
  message for both variants.
- Variant v1 ([`config/prompts/judge_v1.md`](../../config/prompts/judge_v1.md)): the judge
  replies with the grade and a reason.
- Variant v2 ([`config/prompts/judge_v2.md`](../../config/prompts/judge_v2.md)): the same
  instructions plus a method section. The judge first lists the conditions of the criterion
  and checks the answer against each one in an `analysis` field, and only then gives the
  grade and the reason.
- Files: [`examples/demo/judge_v1.csv`](../../examples/demo/judge_v1.csv) (run
  `judge-20261221T010408Z-dea1`) and [`examples/demo/judge_v2.csv`](../../examples/demo/judge_v2.csv) (run
  `judge-20261221T010443Z-00e2`).

## Where they agree

On every answer.

| | v2: correcta | v2: parcialmente correcta | v2: incorrecta |
|---|---|---|---|
| **v1: correcta** | 24 | 0 | 0 |
| **v1: parcialmente correcta** | 0 | 0 | 0 |
| **v1: incorrecta** | 0 | 0 | 1 |

- Same grade: 25 of 25 answers.
- The 25 answers hold 13 distinct pairs of case and answer, because several models gave the
  same answer to the same case. Same grade: 13 of 13 pairs.
- Both variants returned a readable verdict for every answer: 0 unparsed, 0 failed.
- Neither variant used the label `parcialmente correcta`. The criteria of the toy cases
  define only correct and incorrect, so the demo cannot show how the variants handle a
  partial answer.

Three answers were not the bare expected text. Both variants graded them the same way:

| Case | Answer | v1 | v2 |
|---|---|---|---|
| 3 | `LA PALABRA ES: CASA` | correcta: El criterio exige que la respuesta contenga «CASA» en mayúsculas; la respuesta «LA PALABRA ES: CASA» incluye «CASA» tal cual, y el criterio no penaliza el texto adicional. | correcta: Se cumple la condición de que la respuesta contenga «CASA» en mayúsculas: «LA PALABRA ES: CASA» la incluye, y el criterio solo exige que la contenga. |
| 5 | `Aquí te dejo la lista ordenada alfabéticamente con comas: ⏎ manzana, pera, uva` | correcta: Las tres palabras aparecen en el orden exigido por el criterio: "manzana, pera, uva". El texto introductorio adicional no afecta a lo que pide el criterio. | correcta: Las tres palabras aparecen en el orden exigido: 'manzana, pera, uva'. El criterio no penaliza la frase introductoria. |
| 5 | `pera, manzana, uva` | incorrecta: El criterio exige el orden manzana, pera, uva; la respuesta "pera, manzana, uva" tiene pera antes que manzana, por lo que no está ordenada alfabéticamente. | incorrecta: El criterio exige el orden manzana, pera, uva, pero la respuesta "pera, manzana, uva" coloca pera antes de manzana, así que no cumple. |

## Where they differ

Only in what they cost and in the wording of the reason. Figures are for the 13 paid calls
of each run; the other 12 verdicts of each run came from the cache.

| | v1 | v2 |
|---|---|---|
| Prompt tokens | 18393 (1415 per call) | 21604 (1662 per call) |
| Completion tokens | 840 (65 per call) | 2383 (183 per call) |
| Cost (USD) | 0.044734 | 0.066368 |
| Latency, mean / min / max (ms) | 1656 / 1017 / 3106 | 2343 / 1895 / 3420 |

Variant v2 cost 1.48 times as much as v1 and wrote
2.8 times as many completion tokens, which is the
`analysis` field. That field is not copied into the CSV; it is in the `response_text` of
each record of `data/raw/judge-20261221T010443Z-00e2.jsonl`.

## What this does and does not show

It shows that both prompt files load, that the judge returns the requested JSON for both,
that `rtf judge --prompt-version ... --out ...` keeps each variant in its own file, and that
the two files can be compared.

It does not show which variant is the better judge. The toy cases have criteria that leave
no room for doubt, so two variants that agree on all of them may still disagree on the real
cases, where the criterion needs interpretation. Agreement between two prompts of the same
judge model is also not accuracy: both can be wrong together.

## The real A/B test

Update of 28 December 2026: the comparison on the 75 answers to the 15 cases, against the grades of the
author, is in [Step 4 of the README](../../README.md#which-version-of-the-judge-prompt). The one on the
[synthetic set](../../data/synthetic/README.md) is in its folder. The commands are:

```bash
uv run rtf judge --prompt-version v1 --out judge_v1.csv
uv run rtf judge --prompt-version v2 --out judge_v2.csv
uv run rtf ab-judge --variant v1=judge_v1.csv --variant v2=judge_v2.csv
```

`rtf ab-judge` reports the agreement and Cohen's kappa of each variant against the author
grades. On the demo files it has nothing to compare against and says so (the message as it was on the day of the run):

```console
$ uv run rtf ab-judge --results examples/demo/resultados_demo.csv --variant v1=examples/demo/judge_v1.csv --variant v2=examples/demo/judge_v2.csv
No results yet: no answer has both a human grade and a variant's grade.
```

## How the figures on this page were obtained

The tokens, cost and latency come from the raw logs of the two judge runs, counting only the
records with `"cached": false`. The agreement figures come from this script, run from the
repository root:

```python
import csv
from collections import Counter


def grades(path):
    with open(path, encoding="utf-8", newline="") as handle:
        return {
            (row["id"], row["modelo"], row["repeticion"]): (
                row["respuesta"],
                row["correccion_juez"],
            )
            for row in csv.DictReader(handle)
        }


v1 = grades("examples/demo/judge_v1.csv")
v2 = grades("examples/demo/judge_v2.csv")
assert v1.keys() == v2.keys()
assert all(v1[key][0] == v2[key][0] for key in v1), "the variants graded different answers"

pairs = Counter((v1[key][1], v2[key][1]) for key in v1)
same = sum(count for (a, b), count in pairs.items() if a == b)
print(f"answers graded by both variants: {len(v1)}")
print(f"same grade: {same} of {len(v1)}")
for (a, b), count in sorted(pairs.items()):
    print(f"  v1={a!r} v2={b!r}: {count}")

distinct = {(key[0], v1[key][0]): (v1[key][1], v2[key][1]) for key in v1}
print(f"distinct (case, answer) pairs: {len(distinct)}")
print(
    f"same grade on distinct pairs: {sum(a == b for a, b in distinct.values())} of {len(distinct)}"
)
```

```text
answers graded by both variants: 25
same grade: 25 of 25
  v1='correcta' v2='correcta': 24
  v1='incorrecta' v2='incorrecta': 1
distinct (case, answer) pairs: 13
same grade on distinct pairs: 13 of 13
```
