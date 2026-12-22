# Rubric traceability

This table maps the grading rubric and every numbered requirement of the assignment
("Project 2: The robot linguist", *Proyecto 2: El robot lingüista*) to the place in the
repository where it is met, and says honestly how far along it is.

## Status values

| Status | Meaning |
|---|---|
| **Done** | The requirement is fully met by what is in the repository. |
| **Tooling ready** | The code, config or template that supports the requirement exists and is tested, but the data or the text it works on has not been produced yet. |
| **Author pending** | The assignment reserves this part for the author's own work, and it has not been written yet. No tool or agent writes it. |

Most content rows are **Author pending** on purpose: the phenomenon, the test cases, the
criteria, the human grading, the source verification and the analysis must be the author's
own work. Update a row by hand when the part it describes is finished.

The statuses below were last reviewed on 2026-12-22. On that date the root `casos.csv` and
`resultados.csv` held only their header row, no dataset was published, and every "To be
written by the author" box of the README was empty. "Checked in the live smoke run" means
that the tooling behind a row was exercised against the real OpenRouter API on the AI-written
demo fixtures ([`evidence/live-smoke-run.md`](evidence/live-smoke-run.md)). A second live run
used realistic AI-written prompts that are not in the repository
([`evidence/realistic-live-run.md`](evidence/realistic-live-run.md)). Both runs test the
tooling; they meet no requirement of the assignment.

## The eight rubric indicators

| Criterion | Indicator (5 points each) | What the top mark requires | Where | Status |
|---|---|---|---|---|
| 3b | Design of the evaluation | 15 to 20 own cases of varied difficulty, with expected answers and precise criteria, published as a public Hugging Face dataset with a complete card | `casos.csv`, `ficha-dataset.md`, README Step 2 and Step 6; checked by `rtf validate` | Author pending (validator and card template: Tooling ready) |
| 3b | Justification of the role of the linguist | Justifies, with examples from the own evaluation, why designing cases and criteria needs linguistic knowledge | README Step 2, the last line of its author box (justification with examples from the own cases and criteria) | Author pending |
| 3c | Execution and grading | Cases run on at least three models of different kinds, one from Mistral AI; every answer graded and compared with a judge model | `evaluar.py`, `config/evaluation.toml`, `resultados.csv`, README Step 3 and Step 4 | Author pending (run, blind grading, judge and agreement: Tooling ready; run and judge checked in the live smoke run) |
| 3c | Analysis of the results | Accuracy per model, the most interesting failures explained, patterns, assessment of the judge, comparison with the leaderboards | README Step 5 | Author pending (accuracy table: Tooling ready) |
| 3e | Collaboration strategies | Sources of the collaboration report verified; the three strategies analysed critically with primary sources; a reasoned assessment that includes the opposing arguments | README Step 8 (report A) and Step 9 | Author pending |
| 3e | Reflection on collaboration | Relates to the own experience what each profile contributes and why they need to collaborate | README Part 3, "What each profile contributes and why they need to collaborate" | Author pending |
| 3f | Verification of the report | At least eight cited claims of the training report verified, with a summary of correct, inexact and non-existent citations | README Step 8, the verification table and the summary table of report B | Author pending |
| 3f | Contrast with real sources | The report contrasted with at least five real job offers and two real study plans; the training and skills described | README Step 10: the two tables, the comparison box and "Training and skills of a researcher in natural language processing" | Author pending |

## Requirements of the assignment

### Delivery

| # | Requirement | Where | Status |
|---|---|---|---|
| D1 | A GitHub repository with `README.md`, `casos.csv`, `resultados.csv`, `ficha-dataset.md` and `evaluar.py` at the root | Repository root | Tooling ready (the five files exist; `casos.csv`, `resultados.csv`, `ficha-dataset.md` and the author boxes of `README.md` wait for content) |
| D2 | Link to the repository and link to the dataset on Hugging Face | README Step 6 | Author pending |
| D3 | Class presentation of at most five minutes: the phenomenon and the three most interesting failures | Outside the repository | Author pending |

### Part 1: Linguistic evaluation

| # | Requirement | Where | Status |
|---|---|---|---|
| 1.1 | Choose a phenomenon of Spanish that can put a language model in difficulty | README Step 1 | Author pending (the document names the reportative conditional; to be confirmed by the author as their own choice) |
| 1.2 | Explain why it was chosen and what is expected to happen | README Step 1 | Author pending |
| 2.1 | Between 15 and 20 test cases in `casos.csv` | `casos.csv`; checked by `rtf validate` | Author pending (the file holds only the header row) |
| 2.2 | Columns `id`, `entrada`, `respuesta_esperada`, `criterio`, `fenomeno`, the last one identical in every row | `casos.csv` header; `storage/cases.py` rejects any other header | Tooling ready |
| 2.3 | The cases are the author's own: not copied, not asked from a model | `casos.csv` | Author pending (no tool or agent writes cases; `examples/demo/` is labelled as not part of the dataset) |
| 2.4 | Cases of varied difficulty | `casos.csv`, README Step 2 | Author pending |
| 2.5 | Precise grading criteria | `casos.csv`; `rtf validate` flags criteria that are too short | Author pending |
| 3.1 | At least three OpenRouter models of different kinds: large commercial, open weights, small | `config/evaluation.toml`; enforced by `tests/test_repo_files.py` | Tooling ready (five models configured; all five answered in the live smoke run; not run on the author's cases) |
| 3.2 | At least one model from Mistral AI | `config/evaluation.toml`; enforced by the same test | Tooling ready (two Mistral AI models configured; both answered in the live smoke run; not run on the author's cases) |
| 3.3 | A Python script `evaluar.py` that reads `casos.csv`, sends each case to the models and saves every answer in `resultados.csv` | `evaluar.py`, `src/rumor_to_fact/evaluation/` | Tooling ready (checked in the live smoke run) |
| 3.4 | The same system prompt and the same parameters for every model | `config/evaluation.toml` (one `[params]` table, no per-model override), `config/prompts/system.txt` | Tooling ready (every model accepted the shared parameters in both live runs; `max_tokens` was raised to 4000 for all of them after the second) |
| 4.1 | The author grades every answer (`correcta`, `parcialmente correcta`, `incorrecta`) with a short justification when it is not obvious | Columns `correccion` and `justificacion` of `resultados.csv`; `rtf grade` | Author pending (blind grading session: Tooling ready) |
| 4.2 | A judge model grades the same answers with the same criteria, in another column | Columns `correccion_juez` and `justificacion_juez`; `rtf judge`, `config/prompts/` | Tooling ready (both prompt versions checked in both live runs, on AI-written labels in the second) |
| 4.3 | Compare the two gradings: where they agree, where they differ, and who is right | README Step 4, block `AUTO:agreement`; `rtf ab-judge` | Author pending (agreement table and prompt comparison: Tooling ready; both need the author's grades) |
| 5.1 | A table with the accuracy of each model | README Step 5, block `AUTO:accuracy` | Tooling ready (the block shows "No results yet" until there are answers, and a percentage only for a model with every case answered and graded) |
| 5.2 | The three most interesting failures, with input, answer and explanation | README Step 5 | Author pending |
| 5.3 | What the failed cases have in common | README Step 5 | Author pending |
| 5.4 | Differences between large, open and small models | README Step 5 | Author pending |
| 5.5 | Assessment of the judge model: could it replace a person? | README Step 5 | Author pending |
| 5.6 | Comparison with IberBench and with the Spanish index of Artificial Analysis | README Step 5 | Author pending |
| 6.1 | A public dataset in the author's Hugging Face account with `casos.csv` | Hugging Face | Author pending |
| 6.2 | CC BY 4.0 licence | `LICENSE-DATA`, metadata of `ficha-dataset.md` | Tooling ready (applies once the dataset is published) |
| 6.3 | A dataset card that explains the phenomenon and its difficulty, the design and grading of the cases, the results of the models, and the limitations | `ficha-dataset.md` | Author pending (template with valid metadata: Tooling ready) |
| 6.4 | The card copied into `ficha-dataset.md` and the dataset linked from the document | `ficha-dataset.md`, README Step 6 | Author pending |

### Part 2: Verified research

| # | Requirement | Where | Status |
|---|---|---|---|
| 7.1 | A deep research report on collaboration projects between linguists and computer scientists | `docs/research/report-a-collaboration.md` | Author pending (an AI-generated report is in the repository; the author confirms it or replaces it with the output of the tool of their choice) |
| 7.2 | A deep research report on the training and skills of a researcher in natural language processing | `docs/research/report-b-training.md` | Author pending (an AI-generated report is in the repository; the author confirms it or replaces it with the output of the tool of their choice) |
| 7.3 | The link to each conversation or report | `docs/research/README.md`, README Step 7 | Tooling ready (the report files are linked; the agent run that produced them has no shareable conversation link) |
| 7.4 | Which tool was used and why | README Step 7 | Author pending |
| 8.1 | At least eight cited claims chosen from each report | README Step 8 | Author pending (`docs/research/claims-index.md` lists the cited passages to choose from) |
| 8.2 | Every source opened and checked: does it exist, does it support the claim | README Step 8 | Author pending (`docs/research/ai-source-check.md` is an automated quality control of the reports, not this verification) |
| 8.3 | The verification documented in a table with the five columns of the assignment | README Step 8 | Author pending (two empty tables with the required columns: Tooling ready) |
| 8.4 | A summary of how many citations were correct, inexact or non-existent | README Step 8 | Author pending |
| 9.1 | ALIA analysed with the four questions and primary sources, including the two model cards against the press coverage | README Step 9 | Author pending |
| 9.2 | Latxa analysed with the four questions and primary sources | README Step 9 | Author pending |
| 9.3 | #Somos600M analysed with the four questions and primary sources | README Step 9 | Author pending |
| 9.4 | A reasoned assessment of how to split a public budget, with the arguments for the option not chosen | README Step 9 | Author pending |
| 10.1 | At least five real job offers related to natural language processing | README Step 10 | Author pending |
| 10.2 | At least two study plans | README Step 10 | Author pending |
| 10.3 | What they ask for compared with what the report said | README Step 10 | Author pending |

### Part 3: Reflection

| # | Requirement | Where | Status |
|---|---|---|---|
| R1 | Which part a computer scientist without knowledge of language could not have done | README Part 3 | Author pending |
| R2 | Which part a linguist without knowledge of computing could not have done | README Part 3 | Author pending |
| R3 | Whether a deep research report can be trusted without verification, and why | README Part 3 | Author pending |

### Use of AI tools

| # | Requirement | Where | Status |
|---|---|---|---|
| A1 | Declare the use of coding agents for `evaluar.py` or for formatting tables | README, section "AI tools disclosure" | Tooling ready (every AI-written part is listed); the author's confirmation is Author pending |
| A2 | The phenomenon, the cases, the criteria, the human grading, the source verification and the analysis are the author's own work | Every "To be written by the author" box in the README | Author pending |
