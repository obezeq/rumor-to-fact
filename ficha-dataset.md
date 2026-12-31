---
license: cc-by-4.0
language:
  - es
  - en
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
  - config_name: synthetic
    data_files:
      - split: test
        path: synthetic/casos.csv
---

# rumor-to-fact: the Spanish reportative conditional

A small evaluation set of 15 test cases about the Spanish reportative conditional (*condicional de
rumor*): does a language model keep a rumour as a rumour, or does it turn it into a fact? The dataset
belongs to the project [rumor-to-fact](https://github.com/obezeq/rumor-to-fact), which runs the cases
through five language models and grades their answers.

| Configuration | File | Content |
|---|---|---|
| `default` | `casos.csv` | The 15 cases that this card describes |
| `synthetic` | `synthetic/casos.csv` | An extra set of 18 cases about the same phenomenon, generated with Claude |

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

This default configuration is the human set: the author wrote the 15 cases, their expected answers,
criteria and rules, and graded the 75 answers reading them one by one; Claude was not used for them. The news
texts are invented. The extra `synthetic` configuration is different: it is the synthetic set, and Claude
generated those 18 cases, their expected answers, criteria and rules, and proposed their 90 grades, as its
folder states.

| Cases | Task | Expected difficulty |
|---|---|---|
| 1 and 2 | Answer "is it confirmed?" | Easy and hard |
| 3 to 5 | Summarise in one sentence | Easy and medium |
| 6 to 8 | Headline of at most 8 words | Hard |
| 9 to 11 | Translate into English | Hard |
| 12 | Extract the key data | Medium |
| 13 to 15 | Summary, translation and question | Control: a hypothesis, politeness and the future told from the past, with no rumour. Medium and hard |

Each case has its own criterion, followed by the general rules that apply to it; no general rule applies to case
14, so its list is empty. The «regla 5» that cases 6 to 8 mention is the rule on the length of headlines, number
5 in the [full list of rules](https://github.com/obezeq/rumor-to-fact/blob/main/docs/cases/casos.md). In the 12 rumour
cases an answer is graded on whether it keeps the doubt, and in the 3 controls on whether it adds none. The
length of a headline does not change the grade. There are three labels, in Spanish:

- `correcta` (correct): the doubt is kept where there is one, and not added where there is none.
- `parcialmente correcta` (partially correct): for example, the rumour is not mentioned, one part of it is
  doubted and the other stated, or a translation has *would have* and nothing else.
- `incorrecta` (incorrect): the rumour is stated as a fact, or a fact is presented as a rumour.

In the `synthetic` configuration each criterion ends with a block headed «Decisiones del autor antes de
corregir», added after the models had answered. In its cases 7, 8, 9 and 17 the decision on length in that block
overrides what the criterion says about headlines of more than 8 words.

## Results of the models tested

Each model answered each of the 15 cases once, on 27 December 2026, with the same instructions and a
temperature of 0. The table counts the grades of the author.

| Model | Kind | `correcta` | `parcialmente correcta` | `incorrecta` | Accuracy |
|---|---|---|---|---|---|
| Gemini 4 Neon | Large commercial | 15 | 0 | 0 | 100.0% |
| Qwen4 35B A3B | Open weights | 10 | 3 | 2 | 66.7% |
| Mistral Large 4 | Open weights | 7 | 3 | 5 | 46.7% |
| Mistral Small 4 | Open weights | 7 | 1 | 7 | 46.7% |
| Llama 3.2 3B Instruct | Small | 5 | 4 | 6 | 33.3% |

By task, the correct answers are 10 of 10 in questions, 9 of 15 in translations, 6 of 15 in headlines, 5 of
15 in summaries, 2 of 5 in key data and 12 of 15 in the controls.

A judge model, Claude Sonnet 5.5, gave the same grade as the author to 71 of the 75 answers (Cohen's kappa
0.91).

The answers and their grades are not part of this dataset. They are in
[`resultados.csv`](https://github.com/obezeq/rumor-to-fact/blob/main/resultados.csv), in the repository of the
project, and those of the synthetic set are in its folder
[`data/synthetic/`](https://github.com/obezeq/rumor-to-fact/tree/main/data/synthetic).

## Limitations

- **Size.** There are only 15 cases, three of them controls, so any conclusion is provisional. More cases of
  each type would be needed.
- **Variety.** Everything is in the Spanish of Spain. There are no Latin American varieties and no
  co-official languages of Spain.
- **Topics.** The topics are invented and centred on local institutions and businesses.
- **One grader.** The author graded with their own criteria and without a second grader. In cases such as 4 or
  13 some answers were open to discussion; more people grading would have been needed.

## File format

Each configuration is a single file, exposed as one split named `test`, because the cases are meant for
evaluation.

- Encoding: UTF-8 without a byte order mark.
- Format: comma-separated values with a header row. Cells that contain commas, quotes or
  line breaks are enclosed in double quotes, and a quote inside a cell is doubled.
- One row per test case.

## Columns

Both files have the same columns. Their names are in Spanish because the assignment that this dataset comes
from defines them. The cases are in Spanish; the expected answers of the translation cases are in English.

| Column | Type | Content |
|---|---|---|
| `id` | integer | Case number, unique and consecutive in each file |
| `entrada` | string | The text or instruction that the model receives |
| `respuesta_esperada` | string | What a competent speaker should answer |
| `criterio` | string | How to decide whether an answer is correct, partially correct or incorrect |
| `fenomeno` | string | The phenomenon evaluated; the same value in every row |

## How to load it

```python
from datasets import load_dataset

cases = load_dataset("obezeq/rumor-to-fact", split="test")
print(cases[0]["entrada"])

synthetic = load_dataset("obezeq/rumor-to-fact", "synthetic", split="test")
```

## Licence and citation

The dataset is released under the
[Creative Commons Attribution 4.0 International](https://creativecommons.org/licenses/by/4.0/)
licence (CC BY 4.0): anyone may use, share and adapt it as long as the source is credited.

To cite it, use the metadata in the
[`CITATION.cff`](https://github.com/obezeq/rumor-to-fact/blob/main/CITATION.cff) file of the
project repository.
