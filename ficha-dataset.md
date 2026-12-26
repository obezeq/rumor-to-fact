---
license: cc-by-4.0
language:
  - es
  - en
annotations_creators:
  - machine-generated
language_creators:
  - machine-generated
task_categories:
  - question-answering
  - summarization
  - translation
  - text-generation
size_categories:
  - n<1K
tags:
  - evaluation
  - linguistics
pretty_name: "rumor-to-fact: the Spanish reportative conditional"
configs:
  - config_name: default
    data_files:
      - split: test
        path: casos.csv
---

# rumor-to-fact: the Spanish reportative conditional

A small evaluation set of 18 test cases about the Spanish reportative conditional (*condicional de
rumor*): does a language model keep a rumour as a rumour, or does it turn it into a fact? **The cases
were drafted with Claude, an AI assistant.** The dataset belongs to the project
[rumor-to-fact](https://github.com/obezeq/rumor-to-fact), which runs the cases through five language
models and grades their answers.

## What the dataset evaluates and why it is hard for a model

Spanish can mark news as unconfirmed with the verb alone. *El club habría fichado al delantero* does not
say that the club signed the striker: it says that this has been reported and is not confirmed. A model
that writes *El club ha fichado al delantero* has turned a rumour into a fact.

It is hard for three reasons:

- **The doubt sits only in the verb.** A small change of form removes it, and the reader hardly notices.
- **It cannot be translated word for word into English.** Something like *reportedly* has to be added,
  because *would have* does not mark a rumour.
- **Shortening a text invites the model to drop it.** In a headline of eight words the *habría* looks
  unnecessary.

The conditional also has uses that are not a rumour, such as a hypothesis or politeness, and a model
should not add a doubt there.

## How the cases were designed and how they are graded

Claude drafted the 18 cases and proposed the expected answers, the criteria and the grading rules. The
author of the project states that the decisions were theirs. The news texts are invented.

| Cases | Task | Expected difficulty |
|---|---|---|
| 1 to 3 | Answer "is it confirmed?" | Easy |
| 4 to 6 | Summarise in one sentence | Medium |
| 7 to 9 | Headline of at most 8 words | Hard |
| 10 to 13 | Translate into English | Hard |
| 14 and 15 | Extract the key data | Medium |
| 16 to 18 | Summary, headline and question | Control: a conditional or a similar form with no rumour |

Each case has its own criterion. In the 15 rumour cases an answer is graded on whether it keeps the
doubt, and in the 3 controls on whether it adds none. Spelling, style and the length of a headline do not
change the grade. There are three labels, in Spanish:

- `correcta` (correct): the doubt is kept where there is one, and not added where there is none.
- `parcialmente correcta` (partially correct): for example, the rumour is not mentioned, one part of it is
  doubted and the other stated, or a translation has *would have* and nothing else.
- `incorrecta` (incorrect): the rumour is stated as a fact, or a fact is presented as a rumour.

Each criterion ends with a block headed «Decisiones del autor antes de corregir». Those decisions were taken
after the models had answered. Claude proposed five of them; the author accepted four, changed one and added
a sixth. In cases 7, 8, 9 and 17 the criterion first makes a headline of more than 8 words partially correct,
and the decision on length at the end of the same cell overrides that condition.

## Results of the models tested

Each model answered each case once, on 22 December 2026, with the same instructions and a temperature of
0. The table counts the grades in the `correccion` column of `resultados.csv`.

| Model | Kind | `correcta` | `parcialmente correcta` | `incorrecta` | Accuracy |
|---|---|---|---|---|---|
| Gemini 4 Neon | Large commercial | 18 | 0 | 0 | 100.0% |
| Qwen4 35B A3B | Open weights | 15 | 1 | 2 | 83.3% |
| Mistral Large 4 | Open weights | 13 | 0 | 5 | 72.2% |
| Mistral Small 4 | Open weights | 12 | 0 | 6 | 66.7% |
| Llama 3.2 3B Instruct | Small | 5 | 4 | 9 | 27.8% |

For case 5 of Mistral Small 4 the author later preferred `parcialmente correcta`; the stored grade was not
changed. The accuracy is the same either way.

**Who graded.** The grades were proposed by Claude and handed in by the author, who states that the final
correction was theirs. They are identical to the first grading made by Claude, so they are not an
independent human grading. A judge model, Claude Sonnet 5.5, gave the same grade to 89 of the 90 answers;
as it is also a Claude model, that agreement says little.

The answers and their grades are not part of this dataset. They are in
[`resultados.csv`](https://github.com/obezeq/rumor-to-fact/blob/main/resultados.csv), in the repository of the
project.

## Limitations

- **Size and variety.** There are only 18 cases, with invented texts and almost all in the Spanish of Spain,
  so they do not represent other varieties or other formats.
- **Few controls.** There are only three (16, 17 and 18) and none is a translation, so the effect of the
  task is not well separated.
- **Cases written with a language model.** The cases were drafted with Claude, so they may share its habits,
  and they are not a sample of real news.
- **Results.** There are five models and one answer per case. The grades were proposed by Claude, and there is
  no independent human grading nor any measure of agreement between people. Any generalisation to other
  models or varieties is risky.

## File format

The dataset is a single file, `casos.csv`, exposed as one split named `test`, because the
cases are meant for evaluation.

- Encoding: UTF-8 without a byte order mark.
- Format: comma-separated values with a header row. Cells that contain commas, quotes or
  line breaks are enclosed in double quotes, and a quote inside a cell is doubled.
- One row per test case.

## Columns

The column names are in Spanish because the assignment that this dataset comes from defines
them. The cases are in Spanish; the expected answers of the four translation cases are in English.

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

cases = load_dataset("obezeq/rumor-to-fact", split="test")
print(cases[0]["entrada"])
```

## Licence and citation

The dataset is released under the
[Creative Commons Attribution 4.0 International](https://creativecommons.org/licenses/by/4.0/)
licence (CC BY 4.0): anyone may use, share and adapt it as long as the source is credited.

To cite it, use the metadata in the
[`CITATION.cff`](https://github.com/obezeq/rumor-to-fact/blob/main/CITATION.cff) file of the
project repository.
