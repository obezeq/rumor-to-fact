# Demo fixtures

**The cases in `casos_demo.csv` are AI-written demo fixtures. They exist only to test the
tooling. They are NOT part of the dataset and must not be copied into `casos.csv`.**

The assignment requires the phenomenon, the test cases, their expected answers and their
grading criteria to be the author's own work. To keep these fixtures from seeding any of
that, they are about an unrelated toy task (one-word answers such as naming a colour or
continuing a number series) and say nothing about the phenomenon the project evaluates.
They only let the pipeline run end to end, and let the test suite check it, without
touching the real dataset. They use the same columns as `casos.csv`, and their `fenomeno`
value is `tarea de juguete (demo)` so they cannot be mistaken for real cases.
