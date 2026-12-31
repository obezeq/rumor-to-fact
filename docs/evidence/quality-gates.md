# Quality gates

- Date: 2026-12-21.
- Commit: `bca685b` on the branch `test/live-smoke`, the commit before this file was added.
- Tools: ruff 0.17.8, mypy 2.5.0 (strict mode, pydantic plugin), Python 3.12.3, uv 0.12.18.
- Re-run on `main` on the same day, after the smoke run was merged: every gate passed again,
  with 124 formatted files, 49 source files, 704 tests and a coverage of 99.96 %.
- Re-run on 2026-12-22 on the branch `fix/audit-findings`, after the fixes listed in the
  [changelog](../../CHANGELOG.md): lint, format (126 files), types (49 source files) and
  tests (716, coverage 99.96 %) passed.
- Re-run on 2026-12-26 on the branch `docs/author-answers`: lint, format (136 files), types (49 source
  files), tests (738, coverage 99.96 %) and `rtf report --check` passed.
- Re-run on 2026-12-28 on the branch `feat/author-cases`, with the 15 cases: lint, format (141 files), types
  (49 source files), tests (741, coverage 99.96 %), `rtf report --check` and `rtf validate` passed. The
  output below is the one of 2026-12-21, when `casos.csv` and `resultados.csv` were still empty.

Every gate passed. The test suite is the fourth gate; its output is in
[`test-report.md`](test-report.md).

| Gate | Command | Result |
|---|---|---|
| Lint | `uv run ruff check .` | Passed |
| Format | `uv run ruff format --check .` | Passed, 122 files (124 with this file and the test report) |
| Types | `uv run mypy src` | Passed, 49 source files |
| Tests | `uv run pytest -q` | Passed, 704 tests |
| README in sync with the data | `uv run rtf report --check` | Passed |

## Lint

```console
$ uv run ruff check .
All checks passed!
exit code: 0
```

## Format

```console
$ uv run ruff format --check .
122 files already formatted
exit code: 0
```

The 122 files include the Markdown files: this version of ruff also checks the Python code
blocks inside them.

## Types

```console
$ uv run mypy src
Success: no issues found in 49 source files
exit code: 0
```

## README in sync with the data

```console
$ uv run rtf report --check
README.md is up to date.
exit code: 0
```

The root `casos.csv` and `resultados.csv` hold only their header row, so the generated
blocks of the README show that there is no data yet. The smoke run wrote to
`examples/demo/` and did not change them.
