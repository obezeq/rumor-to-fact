"""Blind grading session: the author grades each answer without knowing its model.

The session shows the task, the expected answer, the criterion and the answer. It never
shows the model, the run or the judge's columns, and it shuffles the answers so that
their position in the file does not give the model away either.
"""

import random
from collections.abc import Callable
from enum import Enum

from rumor_to_fact.domain import Case, Grade, ResultRow, is_error_answer


class _Command(Enum):
    """What the grader can type instead of a grade."""

    SKIP = "s"
    QUIT = "q"


_COMMANDS = {command.value: command for command in _Command}
_GRADES = {"c": Grade.CORRECT, "p": Grade.PARTIAL, "i": Grade.INCORRECT} | {
    grade.value: grade for grade in Grade
}
_INTRO = (
    "Blind grading. Answers to grade: {total}. The model behind each answer is hidden.\n"
    "Keys: c = correcta, p = parcialmente correcta, i = incorrecta, "
    "s = skip, q = save and quit."
)
_GRADE_PROMPT = "Grade [c/p/i, s = skip, q = quit]: "
_JUSTIFICATION_PROMPT = "Justification (optional, Enter for none): "


def grade_interactively(
    rows: list[ResultRow],
    cases: list[Case],
    *,
    input_fn: Callable[[str], str] = input,
    output_fn: Callable[[str], None] = print,
    only_missing: bool = True,
    shuffle_seed: int | None = 0,
    on_save: Callable[[list[ResultRow]], None] | None = None,
) -> list[ResultRow]:
    """Ask the author for a grade and an optional justification for each answer.

    Only the author's two columns change, and the rows passed in are not modified. The
    grader types ``c``, ``p`` or ``i`` (or the full label), ``s`` to skip an answer and
    ``q`` to stop; the end of the input stops too. An answer whose case is unknown cannot
    be graded and is not offered. A failed call is not offered either: it holds the
    provider's error text, which can name the model, and there is no answer to grade.

    Args:
        rows: The result rows, graded or not.
        cases: The test cases the rows refer to.
        input_fn: Reads one line from the grader, given a prompt.
        output_fn: Shows one block of text to the grader.
        only_missing: Offer only the answers the author has not graded yet.
        shuffle_seed: Seed of the order in which answers are offered; ``None`` keeps the
            order of ``rows``, which is not blind when the rows are sorted by model.
        on_save: Called with all the rows after each grade and when the grader quits, so
            a session that is interrupted loses nothing.

    Returns:
        The rows in their original order, with the grades given in this session.
    """
    graded = [row.model_copy() for row in rows]
    cases_by_id = {case.id: case for case in cases}
    known = [index for index, row in enumerate(graded) if row.id in cases_by_id]
    gradable = [index for index in known if not is_error_answer(graded[index].respuesta)]
    if len(gradable) < len(known):
        output_fn(
            f"Failed calls skipped: {len(known) - len(gradable)} (there is no answer to grade)."
        )
    queue = [index for index in gradable if graded[index].correccion is None or not only_missing]
    if not queue:
        output_fn("Nothing to grade: every answer that can be graded already has a grade.")
        return graded
    if shuffle_seed is not None:
        random.Random(shuffle_seed).shuffle(queue)

    output_fn(_INTRO.format(total=len(queue)))
    done = 0
    for position, index in enumerate(queue, start=1):
        row = graded[index]
        output_fn(_card(cases_by_id[row.id], row.respuesta, position, len(queue)))
        choice = _ask_choice(input_fn, output_fn)
        if choice is _Command.QUIT:
            _save(on_save, graded)
            break
        if choice is _Command.SKIP:
            continue
        justification = _read(input_fn, _JUSTIFICATION_PROMPT) or ""
        graded[index] = row.model_copy(
            update={"correccion": choice, "justificacion": justification.strip()}
        )
        done += 1
        _save(on_save, graded)
    left = sum(graded[index].correccion is None for index in gradable)
    output_fn(f"Graded this session: {done}. Left to grade: {left}.")
    return graded


def _card(case: Case, answer: str, position: int, total: int) -> str:
    return (
        f"\n--- Answer {position} of {total} (case {case.id}) ---\n"
        f"Task input:\n{case.entrada}\n\n"
        f"Expected answer:\n{case.respuesta_esperada}\n\n"
        f"Criterion:\n{case.criterio}\n\n"
        f"Answer to grade:\n{answer}\n"
    )


def _ask_choice(
    input_fn: Callable[[str], str], output_fn: Callable[[str], None]
) -> Grade | _Command:
    """Ask until the grader types a grade or a command; the end of the input quits."""
    while True:
        typed = _read(input_fn, _GRADE_PROMPT)
        if typed is None:
            return _Command.QUIT
        key = " ".join(typed.casefold().split())
        if key in _COMMANDS:
            return _COMMANDS[key]
        if key in _GRADES:
            return _GRADES[key]
        output_fn("Not a grade: type c, p, i, s or q.")


def _read(input_fn: Callable[[str], str], prompt: str) -> str | None:
    """Read one line, or return ``None`` when the input has ended."""
    try:
        return input_fn(prompt)
    except EOFError:
        return None


def _save(on_save: Callable[[list[ResultRow]], None] | None, rows: list[ResultRow]) -> None:
    if on_save is not None:
        on_save(list(rows))
