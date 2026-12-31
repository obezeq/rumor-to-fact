# Changelog

All notable changes to this project are documented in this file.

The format is based on [Keep a Changelog](https://keepachangelog.com/en/1.1.0/), and the
project follows [Semantic Versioning](https://semver.org/spec/v2.0.0.html).

## [Unreleased]

### Added

- The 15 test cases in `casos.csv`, with their notes and a prediction written before the run in
  `docs/cases/casos.md`. The author wrote the cases, expected answers, criteria and rules and made the
  final revision; Claude was not used for them.
- The run of the five models on the 15 cases (75 answers), the grades of the author, and the grades of the
  judge with both prompt versions, with their evidence pages.
- The answers of the author about the 15 cases in Steps 1, 2, 4 and 5 and in Part 3 of the README.
- The new version of the dataset on Hugging Face, with the 15 cases as the default configuration.
- The `synthetic` configuration of the dataset and `data/synthetic/README.md`.
- One case in full in Step 2 of the README, the four vendors in the two leaderboards, in Step 5, and a table
  that puts the three strategies side by side, in Step 9.
- The raw logs and manifests of the two paid judge runs of 23 December.
- The grading decisions of the synthetic set, with a note in the four headline cases they affect.
- The answers of the author in Steps 7, 9 and 10 and in the parts of Part 3 that do not depend on the 15 cases;
  they are the author's own, written in Spanish and reproduced in English. The earlier answers about the
  synthetic set are no longer in the README, except the explanation of why a model can rank high in a
  leaderboard and fail here.
- The job offers and the study plans in the tables of Step 10.
- The complete dataset card in `ficha-dataset.md`, with the results of the five models.
- The 90 grades of the synthetic set, proposed by Claude and handed in by the author.
- `docs/research/strategies.md` and `docs/research/jobs-and-plans.md`: the facts for Steps 9 and 10,
  collected and checked by AI agents.
- Project scaffold: uv project with a locked environment, ruff, mypy in strict mode and
  pytest.
- Domain model for test cases, evaluated models, grades and result rows.
- Settings loaded from `.env` and the evaluation config loaded from
  `config/evaluation.toml`, with one shared system prompt and one shared set of sampling
  parameters for every model.
- CSV storage for `casos.csv` and `resultados.csv` that round-trips every cell exactly, and
  a merge that keeps the grades of unchanged answers.
- Append-only JSONL log of raw API exchanges that scrubs credentials before writing.
- The `ChatClient` port and an in-memory fake client for tests.
- The `rtf` command-line application, which registers its command modules as they are added.
- The deliverable CSV files with their header rows, and AI-written demo fixtures in
  `examples/demo/` that are not part of the dataset.
- Makefile, pre-commit hooks, editor config, and a CI workflow that runs the quality gates.
- Project document: `README.md` with the sections of the assignment, the generated blocks
  and placeholders for the parts that were still to be written.
- The dataset, published on Hugging Face as [obezeq/rumor-to-fact](https://huggingface.co/datasets/obezeq/rumor-to-fact).
- Animated banner in light and dark variants.
- `docs/research/leaderboards.md`: published figures of IberBench, of the Spanish index of Artificial
  Analysis and of the training data of the evaluated models, collected and checked by AI agents.
- The `AUTO:tasks` block of the README: answers graded `correcta` by each grader per model and group
  of cases. The groups are declared in `config/evaluation.toml`.
- The judge grades of the synthetic set with both prompts, and the first grading of that set, made by
  Claude, in `data/synthetic/grading/`.
- The grading decisions at the end of each criterion of the synthetic set, taken after the models had answered.
- The run of the five models on the 18 synthetic cases: 90 answers.
- The 18 synthetic cases, generated with Claude.
- Step 8: 16 citations of the two research reports verified, with the summary of the verdicts.
- Dataset card template (`ficha-dataset.md`) with Hugging Face metadata.
- Documentation: architecture and reproducibility.
- MIT licence for the code and CC BY 4.0 notice for the data, citation metadata,
  contributing guide, security policy, and issue and pull request templates.
- OpenRouter chat client with retries and backoff, error messages that never carry the key,
  and an on-disk response cache keyed by the SHA-256 hash of the request.
- Evaluation runner behind `evaluar.py` and `rtf run`: a failed or empty call becomes an
  explicit error row, every exchange goes to a raw log, each run writes a manifest, and a
  re-run keeps the grades of unchanged answers. `--dry-run` rehearses a run offline.
- Judge prompts in two versions, a strict verdict parser that marks unreadable replies as
  unparsed, and `rtf judge`.
- Blind, shuffled and resumable grading session, `rtf grade`.
- Per-model accuracy, author-judge agreement with Cohen's kappa, and the comparison of judge
  prompt versions, `rtf ab-judge`.
- `rtf validate` for the rules the assignment sets on `casos.csv`, `rtf status`,
  `rtf report` for the generated README blocks (with `--check` for CI), and `rtf evidence`
  for the run summaries in `docs/evidence/`.
- The two deep research reports of Step 7, the README that says how they were generated, and
  an index of their cited claims, in `docs/research/`.
- Evidence of a live smoke run of the tooling on the demo fixtures against the OpenRouter
  API: the answers and judge grades in `examples/demo/`, the raw logs and manifests in
  `data/`, and the run report, the comparison of the two judge prompts, the test report and
  the quality gates in `docs/evidence/`. None of it is a result of the project.
- An index of every evidence file at the top of `docs/evidence/README.md`.
- A CI workflow that pins its actions by commit, enforces a coverage floor of 95 % on the
  tests and fails when the generated README blocks do not match the data.
- Test isolation: no test can read the real `.env` or open a socket.
- The report of a live run on realistic AI-written prompts, in
  `docs/evidence/realistic-live-run.md`. It is not a result of the project.
- The AI tools disclosure names the AI-written cases of that run.

### Changed

- The accuracy table of the README has five columns; the lenient scores, the counts of each grade and the judge
  table by task are folded.
- The general rules of the 15 cases are numbered, so that the «regla 5» of cases 6 to 8 can be found.
- The 15 cases are the dataset of the project. The earlier set of 18 cases, with its answers and grades,
  moved to `data/synthetic/` as an extra.
- The README, the dataset card and the AI tools disclosure describe the 15 cases; the disclosure is shorter.
- The results by task show one table when both gradings give the same counts.
- The documents of the synthetic set state who made it: Claude generated the cases and proposed the grades,
  which are not an independent human grading.
- The generated README blocks and `rtf status` say "Author grades" instead of "Human grades".
- A re-run never replaces a row the author has graded; `--replace-graded` does, after a
  backup. Answers are saved every few calls and when a run is interrupted.
- Any failure of a call, an empty answer and an answer cut at the token limit become an
  explicit error row; failed calls are left out of the accuracy and of blind grading.
- Requests send `max_tokens` with `provider.require_parameters`, and can carry one shared
  reasoning effort; a test checks the parameters against a catalogue snapshot.
- A dry run writes placeholders that name no model and refuses a file with real answers.
- The judge parser reads only top-level JSON objects and refuses two grades in one reply;
  structured output is dropped only when the provider rejects the format itself.
- Judge runs write a raw log and a manifest, cache only readable verdicts, accept
  `--no-cache` and refuse to mix judges or prompt versions in one file.
- `rtf ab-judge` scores every prompt version on the same answers and reports coverage.
- Accuracy percentages appear only for models with an answer and a grade for every case and
  repetition, and the table counts the graded answers out of the expected ones; the status
  counts only rows of the current cases and config.
- The progress checklist says that there are no cases or no answers yet instead of "0 of 0".
- `max_tokens` is 4000 for every evaluated model (it was 700) and 1000 for the judge (it was
  500), because hidden reasoning cut 7 of 40 answers in the live run on realistic prompts.
- The CI actions are pinned to releases that run on Node 24.
- Saves to `resultados.csv` are locked, and credentials are redacted in one module before a
  response is stored anywhere.
- A relative `--config` path is relative to the current directory in every command.
- The demo fixtures and the test strings are about an unrelated toy task, and the banner
  shows only the project name: "rumor" as an open outline of dots and "fact" as a solid word.
- The README and the reproducibility guide describe the state
  after the live smoke run: the model ids and the shared parameters are checked against the
  real API, the AI tools disclosure names the smoke run, the claims index and how the
  research reports were produced, and the guide lists the demo commands, the CI commands and
  the `--models` and `--workers` options.

### Fixed

- Earlier commits, merge messages and README versions called the 15 author cases drafted with Claude and the
  author's answers drafted or corrected by Claude. That was wrong: the 15 cases, their expected answers,
  criteria and rules, the 75 grades and the author's answers are the author's own work, without Claude. Only
  the earlier synthetic set of 18 cases and its 90 grades were generated and proposed by Claude.
- Earlier commits, merge messages and README versions called the 18 cases of the earlier synthetic set
  author-written and their grades human. That was wrong: those 18 cases were drafted with Claude and their
  grades were proposed by Claude.
- The prediction about the synthetic set is dated before the run on its 18 cases, not before any run: a test on eight
  AI-written prompts had been run earlier that day.
- An answer whose whole token limit went on hidden reasoning is recorded as truncated, not as
  empty, and a truncated answer is never cached.
- A run stops before any call when two cases share an id; one of them used to be lost.
- An API response with half of a surrogate pair no longer stops a run.
- A model with failed or missing answers no longer shows a percentage computed on fewer cases
  than the others.
- The reproducibility guide says how to replace the graded answers of a case that changed.
- The tests no longer fail when a configured model is replaced and its entry is added to the
  catalogue snapshot.

[Unreleased]: https://github.com/obezeq/rumor-to-fact/commits/main
