# Contributing

Thank you for taking an interest in this project. It is a class project with one author, so
please read the first section before opening a pull request.

## What can and cannot be contributed

The assignment behind this repository is individual. Pull requests that add or rewrite the test
cases, their criteria, the grades, the source verification or the analysis cannot be accepted. That
covers `casos.csv`, the grade columns of `resultados.csv`, the folder `data/synthetic/`, and Steps 1 to 10 and Part 3 of the README.
How those parts were made is stated in the [AI tools disclosure](README.md#ai-tools-disclosure).

Fixes and improvements to the tooling are welcome: the `rumor_to_fact` package, the tests,
the CI workflow and the documentation of the tooling. If you think a test case or a criterion
is wrong, open an issue with the "Dataset feedback" template; the author decides what to do
with it.

## Set-up

```bash
uv sync
uvx pre-commit install       # optional: run the hooks on every commit
```

## Branches

Branch from `main` and name the branch after the kind of change:

| Prefix | Use |
|---|---|
| `feat/` | A new capability, for example `feat/judge-grading` |
| `fix/` | A bug fix |
| `docs/` | Documentation only |
| `test/` | Tests only |
| `chore/`, `ci/` | Maintenance and CI |

## Commits

Use [Conventional Commits](https://www.conventionalcommits.org/): `feat:`, `fix:`, `docs:`,
`test:`, `chore:` or `ci:`, followed by a short description in English in the imperative
mood. Keep commits small: one logical change each.

## Quality gates

All four must pass before a pull request is merged. CI runs the same commands.

```bash
uv run ruff check .
uv run ruff format --check .
uv run mypy src
uv run pytest -q
```

`make check` runs them in one go. Write the failing test first, then the code. Tests must not
touch the network: use `FakeChatClient` or mocked HTTP responses.

## Language

Everything in the repository is in English, with three exceptions that the assignment fixes:
the names of the five deliverable files, the column names of the CSV files, and the three
grade labels. Two more texts are Spanish because Spanish is the object of study: the test
cases, and the system prompt sent to the evaluated models (`config/prompts/system.txt`),
which is part of the experiment.

## Secrets

Never commit an API key or paste one into an issue, a log or a test fixture. See
[SECURITY.md](SECURITY.md).
