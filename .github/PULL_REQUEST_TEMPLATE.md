## What this changes

<!-- One or two sentences: what changes and why. -->

## Kind of change

- [ ] `feat`: a new capability of the tooling
- [ ] `fix`: a bug fix
- [ ] `docs`: documentation only
- [ ] `test`, `chore` or `ci`

## Checklist

- [ ] The title follows Conventional Commits and the commits are small.
- [ ] `uv run ruff check .` and `uv run ruff format --check .` pass.
- [ ] `uv run mypy src` passes.
- [ ] `uv run pytest -q` passes, and new behaviour has a test that was written first.
- [ ] No test touches the network.
- [ ] No secret appears in the code, the logs, the fixtures or this description.
- [ ] `casos.csv`, the grade columns of `resultados.csv` and the README sections marked
      "To be written by the author" are untouched: they are the author's own work.
- [ ] If the data or the config changed, the `AUTO` blocks of `README.md` were regenerated
      with `uv run rtf report`.
- [ ] Everything added is in English, apart from the file names, column names and grade
      labels that the assignment fixes.
