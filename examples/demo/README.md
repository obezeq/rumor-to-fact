# Demo fixtures

**The cases in `casos_demo.csv` are AI-written demo fixtures. They exist only to test the
tooling. They are NOT part of the dataset and must not be copied into `casos.csv`.**

The assignment requires the test cases, their expected answers and their grading criteria
to be the author's own work. These five rows only let the pipeline run end to end (and
let the test suite check it) without touching the real dataset. They use the same columns
as `casos.csv`, and their `fenomeno` value ends in `(demo)` so they cannot be mistaken
for real cases.
