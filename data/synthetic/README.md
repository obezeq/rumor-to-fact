# Synthetic set

Before the 15 cases of the project, the same five models answered 18 other cases about the Spanish
reportative conditional. This folder keeps them as an extra. **The cases are synthetic: Claude generated
them, with their expected answers and criteria, and Claude also proposed their grades**, which the author handed in without
changes. They are not an independent human grading. The 15 cases of the main dataset and their 75 grades
are the human/author set: the author wrote the cases and graded the answers without Claude.

The results of the project come from [`casos.csv`](../../casos.csv) and
[`resultados.csv`](../../resultados.csv) at the root of the repository, not from this folder. The README
shows both sets [side by side](../../README.md#extra-the-synthetic-set).

| File | Content |
|---|---|
| [`casos.csv`](casos.csv) | The 18 cases, with the same columns as the main file |
| [`casos.md`](casos.md) | The same cases with their rules and their difficulty, in Spanish |
| [`resultados.csv`](resultados.csv) | The 90 answers with the grades proposed by Claude (`correccion`) and the grades of the judge model, prompt v2 (`correccion_juez`) |
| [`judge/v1.csv`](judge/v1.csv), [`judge/v2.csv`](judge/v2.csv) | The grades of the judge with each version of its prompt |
| [`grading/`](grading/README.md) | The record of the gradings |

In the [dataset on Hugging Face](https://huggingface.co/datasets/obezeq/rumor-to-fact) these cases are the
configuration `synthetic`.

Each criterion ends with a block headed «Decisiones del autor antes de corregir», added on
23 December 2026, after the models had answered. In the headline cases (7, 8, 9 and 17) its decision
on length overrides what the criterion says about headlines of more than 8 words.

## Results

| Model | `correcta` | `parcialmente correcta` | `incorrecta` | Accuracy |
|---|---|---|---|---|
| Gemini 4 Neon | 18 | 0 | 0 | 100.0% |
| Qwen4 35B A3B | 15 | 1 | 2 | 83.3% |
| Mistral Large 4 | 13 | 0 | 5 | 72.2% |
| Mistral Small 4 | 12 | 0 | 6 | 66.7% |
| Llama 3.2 3B Instruct | 5 | 4 | 9 | 27.8% |

For case 5 of Mistral Small 4 the author later preferred `parcialmente correcta`, the grade of the judge with
prompt v2; the stored grade is still `incorrecta`.

The judge gave the same grade to 89 of the 90 answers with prompt v2 and to all 90 with v1. The judge is a
Claude model too, so that agreement says little.

## Where the runs are

The answers come from the run `20261222T111729Z-fd48` and the judge grades from the judge runs of
23 December 2026. Their raw logs and manifests are in [`data/raw/`](../raw/) and [`data/runs/`](../runs/),
together with the other runs of the project. Those manifests name the files as they were called then:
`casos.csv` and `resultados.csv` at the root.

To repeat the comparison of the two judge prompts without calling the API:

```bash
uv run rtf ab-judge --results data/synthetic/resultados.csv \
  --variant v1=data/synthetic/judge/v1.csv --variant v2=data/synthetic/judge/v2.csv
```
