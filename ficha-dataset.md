---
license: cc-by-4.0
language:
  - es
# author: adjust task_categories to the task types of your cases
task_categories:
  - text-generation
size_categories:
  - n<1K
pretty_name: "rumor-to-fact: the Spanish reportative conditional"
configs:
  - config_name: default
    data_files:
      - split: test
        path: casos.csv
---

# rumor-to-fact: the Spanish reportative conditional

> [!NOTE]
> **This file is a template.** It is the dataset card (`README.md` of the dataset) to publish
> on Hugging Face together with `casos.csv`. The metadata block above and the sections on the
> file format are ready. The four sections that the assignment requires are reserved for the
> author and are marked "To be written by the author". Before publishing, remove this notice
> and every "To be written by the author" box (Hugging Face does not render these boxes), and
> replace `<hf-username>` in the loading example.

A small evaluation set of hand-written test cases about the Spanish reportative conditional
(*condicional de rumor*). It is the dataset of the project
[rumor-to-fact](https://github.com/obezeq/rumor-to-fact), which runs the cases through
several language models and grades their answers.

## What the dataset evaluates and why it is hard for a model

> [!IMPORTANT]
> **To be written by the author.**
> The assignment asks the card to explain "which phenomenon it evaluates and why it is difficult for a model".

## How the cases were designed and how they are graded

> [!IMPORTANT]
> **To be written by the author.**
> The assignment asks the card to explain "how the cases were designed and how they are graded".

## Results of the models tested

> [!IMPORTANT]
> **To be written by the author.**
> The assignment asks the card to explain "which results the models you tested obtained".

## Limitations

> [!IMPORTANT]
> **To be written by the author.**
> The assignment asks the card to explain "which limitations the dataset has (size, variety or biases)".

## File format

The dataset is a single file, `casos.csv`, exposed as one split named `test`, because the
cases are meant for evaluation.

- Encoding: UTF-8 without a byte order mark.
- Format: comma-separated values with a header row. Cells that contain commas, quotes or
  line breaks are enclosed in double quotes, and a quote inside a cell is doubled.
- One row per test case.

## Columns

The column names are in Spanish because the assignment that this dataset comes from defines
them. The text of the cases is in Spanish.

| Column | Type | Content |
|---|---|---|
| `id` | integer | Case number, unique and consecutive |
| `entrada` | string | The text or instruction that the model receives |
| `respuesta_esperada` | string | What a competent speaker should answer |
| `criterio` | string | How to decide whether an answer is correct, partially correct or incorrect |
| `fenomeno` | string | The phenomenon evaluated; the same value in every row |

## How to load it

```python
from datasets import load_dataset

# Replace <hf-username> with the account that publishes the dataset.
cases = load_dataset("<hf-username>/rumor-to-fact", split="test")
```

## Grading labels

Answers to these cases are graded with three labels, in Spanish as the assignment defines
them: `correcta` (correct), `parcialmente correcta` (partially correct) and `incorrecta`
(incorrect). The answers of the models and their grades are not part of this dataset; they
are in `resultados.csv` in the project repository.

## Licence and citation

The dataset is released under the
[Creative Commons Attribution 4.0 International](https://creativecommons.org/licenses/by/4.0/)
licence (CC BY 4.0): anyone may use, share and adapt it as long as the source is credited.

To cite it, use the metadata in the
[`CITATION.cff`](https://github.com/obezeq/rumor-to-fact/blob/main/CITATION.cff) file of the
project repository.
