# Rubric traceability

This table maps the grading rubric and every numbered requirement of the assignment
("Project 2: The robot linguist", *Proyecto 2: El robot lingüista*) to the place in the
repository where it is met, and says honestly how far along it is.

## Status values

| Status | Meaning |
|---|---|
| **Done** | The requirement is fully met by what is in the repository. |
| **Partly met** | Part of the requirement is met; the row says what is missing. |
| **Not met** | The requirement is not met as the assignment writes it; the row says why. |
| **Pending** | It is still to be done; the row says what. |

The statuses were last reviewed on 2026-12-26. The author states that Claude was used in almost all the
phases of the project ([AI tools disclosure](../README.md#ai-tools-disclosure)). **Done** says that the
content is there, not that the author made it without AI: rows 2.3, 4.1 and A2 say where the assignment
asks for the author's own work.

## The eight rubric indicators

| Criterion | Indicator (5 points each) | What the top mark requires | Where | Status |
|---|---|---|---|---|
| 3b | Design of the evaluation | 15 to 20 own cases of varied difficulty, with expected answers and precise criteria, published as a public Hugging Face dataset with a complete card | `casos.csv`, `ficha-dataset.md`, README Step 2 and Step 6; checked by `rtf validate` | Not met: the 18 cases were drafted with Claude, so they are not the author's own, and the dataset is not published yet. The varied difficulty, the expected answers, the criteria and the card are in place |
| 3b | Justification of the role of the linguist | Justifies, with examples from the own evaluation, why designing cases and criteria needs linguistic knowledge | README Step 2, "Why designing the cases takes a linguist" | Done |
| 3c | Execution and grading | Cases run on at least three models of different kinds, one from Mistral AI; every answer graded and compared with a judge model | `evaluar.py`, `config/evaluation.toml`, `resultados.csv`, README Step 3 and Step 4 | Partly met: 90 answers from five models, each with an author grade and a judge grade. The author grades were proposed by Claude (row 4.1) |
| 3c | Analysis of the results | Accuracy per model, the most interesting failures explained, patterns, assessment of the judge, comparison with the leaderboards | README Step 5 | Done (the figures rest on grades proposed by Claude) |
| 3e | Collaboration strategies | Sources of the collaboration report verified; the three strategies analysed critically with primary sources; a reasoned assessment that includes the opposing arguments | README Step 8 (report A) and Step 9, `docs/research/strategies.md` | Done |
| 3e | Reflection on collaboration | Relates to the own experience what each profile contributes and why they need to collaborate | README Part 3, "What each profile contributes and why they need to collaborate" | Done |
| 3f | Verification of the report | At least eight cited claims of the training report verified, with a summary of correct, inexact and non-existent citations | README Step 8, the verification table and the summary table of report B | Done (Claude picked the citations and checked them first; the author states that the check was theirs) |
| 3f | Contrast with real sources | The report contrasted with at least five real job offers and two real study plans; the training and skills described | README Step 10, `docs/research/jobs-and-plans.md` | Done (seven offers and three study plans) |

## Requirements of the assignment

### Delivery

| # | Requirement | Where | Status |
|---|---|---|---|
| D1 | A GitHub repository with `README.md`, `casos.csv`, `resultados.csv`, `ficha-dataset.md` and `evaluar.py` at the root | Repository root | Done |
| D2 | Link to the repository and link to the dataset on Hugging Face | README Step 6 | Pending (the dataset is not published yet, so there is no link to it) |
| D3 | Class presentation of at most five minutes: the phenomenon and the three most interesting failures | Outside the repository | Pending (on the day of delivery) |

### Part 1: Linguistic evaluation

| # | Requirement | Where | Status |
|---|---|---|---|
| 1.1 | Choose a phenomenon of Spanish that can put a language model in difficulty | README Step 1 | Done (the reportative conditional, suggested by the assistant and chosen by the author) |
| 1.2 | Explain why it was chosen and what is expected to happen | README Step 1 | Done |
| 2.1 | Between 15 and 20 test cases in `casos.csv` | `casos.csv`; checked by `rtf validate` | Done (18 cases) |
| 2.2 | Columns `id`, `entrada`, `respuesta_esperada`, `criterio`, `fenomeno`, the last one identical in every row | `casos.csv` header; `storage/cases.py` rejects any other header | Done |
| 2.3 | The cases are the author's own: not copied, not asked from a model | `casos.csv`, README Step 2 | Not met: the cases were drafted with Claude, so they do not meet this requirement as written |
| 2.4 | Cases of varied difficulty | `casos.csv`, README Step 2 | Done (3 easy, 5 medium, 7 hard, 3 controls) |
| 2.5 | Precise grading criteria | `casos.csv`; `rtf validate` flags criteria that are too short | Done (criteria proposed by Claude) |
| 3.1 | At least three OpenRouter models of different kinds: large commercial, open weights, small | `config/evaluation.toml`; enforced by `tests/test_repo_files.py` | Done (five models, 18 answers each) |
| 3.2 | At least one model from Mistral AI | `config/evaluation.toml`; enforced by the same test | Done (Mistral Large 4 and Mistral Small 4) |
| 3.3 | A Python script `evaluar.py` that reads `casos.csv`, sends each case to the models and saves every answer in `resultados.csv` | `evaluar.py`, `src/rumor_to_fact/evaluation/` | Done (90 answers, no failed call) |
| 3.4 | The same system prompt and the same parameters for every model | `config/evaluation.toml` (one `[params]` table, no per-model override), `config/prompts/system.txt` | Done |
| 4.1 | The author grades every answer (`correcta`, `parcialmente correcta`, `incorrecta`) with a short justification when it is not obvious | Columns `correccion` and `justificacion` of `resultados.csv`; `data/grading/` | Partly met: the 90 answers have a grade, but the grades were proposed by Claude and handed in by the author, who states that the final correction was theirs. They are identical to the first grading made by Claude |
| 4.2 | A judge model grades the same answers with the same criteria, in another column | Columns `correccion_juez` and `justificacion_juez`; `rtf judge`, `config/prompts/` | Done (90 of 90, with prompt v2; prompt v1 kept apart in `data/judge/`) |
| 4.3 | Compare the two gradings: where they agree, where they differ, and who is right | README Step 4, block `AUTO:agreement` and "Where the two gradings agree and who is right"; `rtf ab-judge` | Done (they agree on 89 of 90; both gradings come from Claude models) |
| 5.1 | A table with the accuracy of each model | README Step 5, block `AUTO:accuracy` | Done |
| 5.2 | The three most interesting failures, with input, answer and explanation | README Step 5 | Done |
| 5.3 | What the failed cases have in common | README Step 5 | Done |
| 5.4 | Differences between large, open and small models | README Step 5 | Done |
| 5.5 | Assessment of the judge model: could it replace a person? | README Step 5 | Done |
| 5.6 | Comparison with IberBench and with the Spanish index of Artificial Analysis | README Step 5, `docs/research/leaderboards.md` | Done |
| 6.1 | A public dataset in the author's Hugging Face account with `casos.csv` | Hugging Face | Pending (prepared, not published yet) |
| 6.2 | CC BY 4.0 licence | `LICENSE-DATA`, metadata of `ficha-dataset.md` | Done (it applies to the dataset once it is published) |
| 6.3 | A dataset card that explains the phenomenon and its difficulty, the design and grading of the cases, the results of the models, and the limitations | `ficha-dataset.md` | Done |
| 6.4 | The card copied into `ficha-dataset.md` and the dataset linked from the document | `ficha-dataset.md`, README Step 6 | Partly met: the card is in `ficha-dataset.md`; the link is missing until the dataset is published |

### Part 2: Verified research

| # | Requirement | Where | Status |
|---|---|---|---|
| 7.1 | A deep research report on collaboration projects between linguists and computer scientists | `docs/research/report-a-collaboration.md` | Done (generated by Claude) |
| 7.2 | A deep research report on the training and skills of a researcher in natural language processing | `docs/research/report-b-training.md` | Done (generated by Claude) |
| 7.3 | The link to each conversation or report | `docs/research/README.md`, README Step 7 | Partly met: the report files are linked, but the agent run that produced them has no shareable conversation link |
| 7.4 | Which tool was used and why | README Step 7 | Done |
| 8.1 | At least eight cited claims chosen from each report | README Step 8 | Done (eight per report, picked by Claude) |
| 8.2 | Every source opened and checked: does it exist, does it support the claim | README Step 8 | Done (checked first by Claude; the author states that the check was theirs) |
| 8.3 | The verification documented in a table with the five columns of the assignment | README Step 8 | Done |
| 8.4 | A summary of how many citations were correct, inexact or non-existent | README Step 8 | Done (13 correct, 3 inexact, 0 non-existent) |
| 9.1 | ALIA analysed with the four questions and primary sources, including the two model cards against the press coverage | README Step 9, `docs/research/strategies.md` | Done |
| 9.2 | Latxa analysed with the four questions and primary sources | README Step 9, `docs/research/strategies.md` | Done |
| 9.3 | #Somos600M analysed with the four questions and primary sources | README Step 9, `docs/research/strategies.md` | Done |
| 9.4 | A reasoned assessment of how to split a public budget, with the arguments for the option not chosen | README Step 9 | Done |
| 10.1 | At least five real job offers related to natural language processing | README Step 10, `docs/research/jobs-and-plans.md` | Done (seven offers) |
| 10.2 | At least two study plans | README Step 10, `docs/research/jobs-and-plans.md` | Done (three plans, one of them awaiting approval) |
| 10.3 | What they ask for compared with what the report said | README Step 10 | Done |

### Part 3: Reflection

| # | Requirement | Where | Status |
|---|---|---|---|
| R1 | Which part a computer scientist without knowledge of language could not have done | README Part 3 | Done |
| R2 | Which part a linguist without knowledge of computing could not have done | README Part 3 | Done |
| R3 | Whether a deep research report can be trusted without verification, and why | README Part 3 | Done |

### Use of AI tools

| # | Requirement | Where | Status |
|---|---|---|---|
| A1 | Declare the use of coding agents for `evaluar.py` or for formatting tables | README, section "AI tools disclosure" | Done |
| A2 | The phenomenon, the cases, the criteria, the human grading, the source verification and the analysis are the author's own work | README, section "AI tools disclosure" | Not met: Claude was used in almost all the phases, including the idea, the cases, the criteria and the grading sheets |
