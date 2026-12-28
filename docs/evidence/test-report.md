# Test report

- Date: 2026-12-21.
- Commit: `bca685b` on the branch `test/live-smoke`, the commit before this file was added.
  This file and `quality-gates.md` contain no code, so they do not change the result.
- Environment: Python 3.12.3, pytest 9.2.0, Linux, one process (no parallel runner).
- Re-run on `main` on the same day, after the smoke run was merged: the same 704 tests
  passed with the same coverage.
- Re-run on 2026-12-22 on the branch `fix/audit-findings`: 716 tests passed, with a coverage
  of 99.96 % (1906 statements, 370 branches).
- Re-run on 2026-12-26 on the branch `docs/author-answers`: 738 tests passed, with a coverage of 99.96 %
  (1978 statements, 400 branches).
- Re-run on 2026-12-28 on the branch `feat/author-cases`: 741 tests passed, with the same coverage. The
  figures below are those of 2026-12-21.
- Network: the tests never reach the network and never read the real `.env`; see
  [`tests/README.md`](../../tests/README.md).

## Result

**704 tests, 704 passed, 0 failed, 0 skipped.** Coverage with branches: 99.96 %
(1883 statements, 0 missed; 364 branches, 1 partly covered). The floor set in CI is 95 %.

## Tests per area

| Area | Tests |
|---|---|
| `tests/analysis/` | 45 |
| `tests/cli/` | 108 |
| `tests/evaluation/` | 81 |
| `tests/grading/` | 37 |
| `tests/judging/` | 128 |
| `tests/llm/` | 84 |
| `tests/reporting/` | 81 |
| `tests/storage/` | 50 |
| `tests/test_domain.py` | 27 |
| `tests/test_evaluar.py` | 20 |
| `tests/test_isolation.py` | 2 |
| `tests/test_redaction.py` | 3 |
| `tests/test_repo_files.py` | 9 |
| `tests/test_settings.py` | 16 |
| `tests/test_validation.py` | 13 |
| **Total** | **704** |

## `uv run pytest -q`

```console
$ uv run pytest -q
........................................................................ [ 10%]
........................................................................ [ 20%]
........................................................................ [ 30%]
........................................................................ [ 40%]
........................................................................ [ 51%]
........................................................................ [ 61%]
........................................................................ [ 71%]
........................................................................ [ 81%]
........................................................................ [ 92%]
........................................................                 [100%]
704 passed in 5.48s
exit code: 0
```

## `uv run pytest -q --cov --cov-report=term-missing --cov-fail-under=95`

This is the command the CI workflow runs.

```console
$ uv run pytest -q --cov --cov-report=term-missing --cov-fail-under=95
........................................................................ [ 10%]
........................................................................ [ 20%]
........................................................................ [ 30%]
........................................................................ [ 40%]
........................................................................ [ 51%]
........................................................................ [ 61%]
........................................................................ [ 71%]
........................................................................ [ 81%]
........................................................................ [ 92%]
........................................................                 [100%]
================================ tests coverage ================================
_______________ coverage: platform linux, python 3.12.3-final-0 ________________

Name                                        Stmts   Miss Branch BrPart  Cover   Missing
---------------------------------------------------------------------------------------
src/rumor_to_fact/__init__.py                   0      0      0      0   100%
src/rumor_to_fact/analysis/__init__.py          0      0      0      0   100%
src/rumor_to_fact/analysis/ab.py               63      0     16      0   100%
src/rumor_to_fact/analysis/accuracy.py         37      0      6      0   100%
src/rumor_to_fact/analysis/agreement.py        43      0     10      0   100%
src/rumor_to_fact/cli/__init__.py               0      0      0      0   100%
src/rumor_to_fact/cli/_project.py              44      0      0      0   100%
src/rumor_to_fact/cli/ab.py                    44      0     12      0   100%
src/rumor_to_fact/cli/app.py                   15      0      2      0   100%
src/rumor_to_fact/cli/grade.py                 14      0      2      0   100%
src/rumor_to_fact/cli/judge.py                105      0     24      0   100%
src/rumor_to_fact/cli/report.py                45      0      8      0   100%
src/rumor_to_fact/cli/run.py                   38      0      4      0   100%
src/rumor_to_fact/cli/status.py                 8      0      0      0   100%
src/rumor_to_fact/cli/validate.py              20      0      6      0   100%
src/rumor_to_fact/domain.py                    64      0      2      0   100%
src/rumor_to_fact/evaluation/__init__.py        0      0      0      0   100%
src/rumor_to_fact/evaluation/execution.py      63      0     10      0   100%
src/rumor_to_fact/evaluation/manifest.py       12      0      0      0   100%
src/rumor_to_fact/evaluation/merging.py        38      0      6      0   100%
src/rumor_to_fact/evaluation/paths.py          16      0      0      0   100%
src/rumor_to_fact/evaluation/runner.py         84      0     18      0   100%
src/rumor_to_fact/evaluation/summary.py        22      0      8      0   100%
src/rumor_to_fact/evaluation/wiring.py         24      0      6      0   100%
src/rumor_to_fact/grading/__init__.py           0      0      0      0   100%
src/rumor_to_fact/grading/session.py           64      0     20      0   100%
src/rumor_to_fact/grading/store.py             33      0      8      1    98%   64->exit
src/rumor_to_fact/judging/__init__.py           0      0      0      0   100%
src/rumor_to_fact/judging/judge.py            151      0     36      0   100%
src/rumor_to_fact/judging/manifest.py          42      0      8      0   100%
src/rumor_to_fact/judging/prompts.py           39      0      2      0   100%
src/rumor_to_fact/llm/__init__.py               0      0      0      0   100%
src/rumor_to_fact/llm/base.py                  31      0      0      0   100%
src/rumor_to_fact/llm/cache.py                 43      0      4      0   100%
src/rumor_to_fact/llm/fake.py                  10      0      0      0   100%
src/rumor_to_fact/llm/openrouter.py           145      0     38      0   100%
src/rumor_to_fact/redaction.py                 22      0     10      0   100%
src/rumor_to_fact/reporting/__init__.py         0      0      0      0   100%
src/rumor_to_fact/reporting/evidence.py       150      0     30      0   100%
src/rumor_to_fact/reporting/progress.py        40      0      6      0   100%
src/rumor_to_fact/reporting/readme.py          71      0     18      0   100%
src/rumor_to_fact/reporting/tables.py          17      0      4      0   100%
src/rumor_to_fact/settings.py                  58      0      6      0   100%
src/rumor_to_fact/storage/__init__.py           0      0      0      0   100%
src/rumor_to_fact/storage/cases.py             13      0      2      0   100%
src/rumor_to_fact/storage/raw_log.py           13      0      0      0   100%
src/rumor_to_fact/storage/results.py           65      0     12      0   100%
src/rumor_to_fact/storage/table.py             30      0      8      0   100%
src/rumor_to_fact/validation.py                47      0     12      0   100%
---------------------------------------------------------------------------------------
TOTAL                                        1883      0    364      1    99%
Required test coverage of 95% reached. Total coverage: 99.96%
704 passed in 11.21s
exit code: 0
```

The one branch that is partly covered is in `src/rumor_to_fact/grading/store.py`, line 64:
the path that leaves `flush` when there is nothing to save.
