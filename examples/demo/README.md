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

## Output of the live smoke run

The other files in this folder were written by the live smoke run of 2026-12-21, which sent
these five toy cases to the configured models through the OpenRouter API to check the
tooling end to end. They are not results of the project.

| File | Written by | Content |
|---|---|---|
| `resultados_demo.csv` | `evaluar.py`, then `rtf judge` | The 25 answers (5 cases, 5 models) with the grades of the judge model, prompt v2 |
| `judge_v1.csv` | `rtf judge --prompt-version v1 --out` | The same answers graded with judge prompt v1 |
| `judge_v2.csv` | `rtf judge --prompt-version v2 --out` | The same answers graded with judge prompt v2 |

The columns `correccion` and `justificacion` are empty in the three files: nobody has
graded these answers by hand, and the grades in `correccion_juez` come from the judge model
alone. The run is described in
[`docs/evidence/live-smoke-run.md`](../../docs/evidence/live-smoke-run.md) and the two judge
prompts are compared in
[`docs/evidence/judge-ab-demo.md`](../../docs/evidence/judge-ab-demo.md).
