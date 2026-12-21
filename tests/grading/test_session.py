import re

import pytest

from rumor_to_fact.domain import Case, Grade, ResultRow
from rumor_to_fact.grading.session import grade_interactively


class Script:
    """Scripted keyboard input that also records what the grader was shown."""

    def __init__(self, *answers: str) -> None:
        self._answers = list(answers)
        self.prompts: list[str] = []
        self.shown: list[str] = []

    def read(self, prompt: str) -> str:
        self.prompts.append(prompt)
        if not self._answers:
            raise EOFError
        return self._answers.pop(0)

    def show(self, text: str) -> None:
        self.shown.append(text)

    @property
    def screen(self) -> str:
        return "\n".join([*self.shown, *self.prompts])

    @property
    def unread(self) -> list[str]:
        return list(self._answers)


def make_case(case_id: int) -> Case:
    return Case(
        id=case_id,
        entrada=f"Entrada de prueba {case_id}",
        respuesta_esperada=f"Respuesta esperada de prueba {case_id}",
        criterio=f"Criterio de prueba {case_id}",
        fenomeno="fenómeno de prueba",
    )


def make_row(case_id: int, modelo: str = "acme/zeta-9000", **fields: object) -> ResultRow:
    values: dict[str, object] = {
        "id": case_id,
        "modelo": modelo,
        "tipo_modelo": "kind-sentinel",
        "respuesta": f"Respuesta al caso {case_id} de {modelo.replace('/', ' ')}",
        "correccion_juez": Grade.INCORRECT,
        "justificacion_juez": "nota-del-juez-sentinel",
        "ejecucion": "run-sentinel",
        **fields,
    }
    return ResultRow.model_validate(values)


def grade(
    script: Script,
    rows: list[ResultRow],
    cases: list[Case],
    *,
    only_missing: bool = True,
    shuffle_seed: int | None = None,
) -> list[ResultRow]:
    return grade_interactively(
        rows,
        cases,
        input_fn=script.read,
        output_fn=script.show,
        only_missing=only_missing,
        shuffle_seed=shuffle_seed,
    )


def shown_cases(script: Script) -> list[int]:
    """Return the case numbers of the answers the grader was shown, in order."""
    return [int(number) for number in re.findall(r"Entrada de prueba (\d+)", script.screen)]


CASES = [make_case(1), make_case(2), make_case(3)]


@pytest.mark.parametrize(
    ("typed", "expected"),
    [
        ("c", Grade.CORRECT),
        ("p", Grade.PARTIAL),
        ("i", Grade.INCORRECT),
        ("C", Grade.CORRECT),
        (" p ", Grade.PARTIAL),
        ("correcta", Grade.CORRECT),
        ("Parcialmente  Correcta", Grade.PARTIAL),
        ("INCORRECTA", Grade.INCORRECT),
    ],
)
def test_a_key_or_a_full_label_sets_the_grade(typed: str, expected: Grade) -> None:
    script = Script(typed, "")

    graded = grade(script, [make_row(1)], CASES)

    assert graded[0].correccion is expected
    assert graded[0].justificacion == ""
    assert script.unread == []


def test_the_optional_justification_is_saved_with_the_grade() -> None:
    script = Script("p", "  Falta la segunda condición, «creo».  ")

    graded = grade(script, [make_row(1)], CASES)

    assert graded[0].correccion is Grade.PARTIAL
    assert graded[0].justificacion == "Falta la segunda condición, «creo»."


def test_shows_the_case_and_the_answer() -> None:
    script = Script("c", "")
    row = make_row(2)

    grade(script, [row], CASES)

    for text in (
        "Entrada de prueba 2",
        "Respuesta esperada de prueba 2",
        "Criterio de prueba 2",
        row.respuesta,
    ):
        assert text in script.screen


def test_never_shows_the_model_the_run_or_the_judge_columns() -> None:
    script = Script("c", "", "x", "p", "una nota", "s")
    rows = [
        make_row(1, modelo="acme/zeta-9000", respuesta="Una respuesta cualquiera"),
        make_row(2, modelo="other/omega-7", respuesta="Otra respuesta"),
        make_row(3, modelo="acme/zeta-9000", respuesta="Y otra más"),
    ]

    grade(script, rows, CASES)

    hidden = ("acme", "zeta", "omega", "kind-sentinel", "run-sentinel", "nota-del-juez")
    for text in hidden:
        assert text not in script.screen
    assert "judge" not in script.screen.casefold()


def test_the_answers_are_presented_in_a_shuffled_but_repeatable_order() -> None:
    numbers = list(range(1, 13))
    cases = [make_case(number) for number in numbers]
    rows = [make_row(number) for number in numbers]

    def presented(seed: int | None) -> list[int]:
        script = Script(*(["s"] * len(rows)))
        grade(script, rows, cases, shuffle_seed=seed)
        return shown_cases(script)

    assert presented(None) == numbers
    assert presented(0) != numbers
    assert sorted(presented(0)) == numbers
    assert presented(0) == presented(0)
    assert presented(0) != presented(1)


def test_shuffling_does_not_change_the_order_of_the_returned_rows() -> None:
    cases = [make_case(number) for number in range(1, 9)]
    rows = [make_row(number) for number in range(1, 9)]
    script = Script(*(["c", ""] * 8))

    graded = grade(script, rows, cases, shuffle_seed=3)

    assert [row.id for row in graded] == list(range(1, 9))
    assert all(row.correccion is Grade.CORRECT for row in graded)


def test_the_grade_lands_on_the_row_that_was_shown() -> None:
    cases = [make_case(number) for number in range(1, 9)]
    rows = [make_row(number) for number in range(1, 9)]
    script = Script("i", "esta sola")

    graded = grade(script, rows, cases, shuffle_seed=5)

    (marked,) = [row for row in graded if row.correccion is not None]
    assert marked.id == shown_cases(script)[0]
    assert marked.justificacion == "esta sola"


def test_an_unknown_key_asks_again_without_grading() -> None:
    script = Script("x", "", "correct", "c", "")

    graded = grade(script, [make_row(1)], CASES)

    assert graded[0].correccion is Grade.CORRECT
    assert sum("Not a grade" in text for text in script.shown) == 3


def test_s_skips_the_answer_and_leaves_it_ungraded() -> None:
    script = Script("s", "c", "")

    graded = grade(script, [make_row(1), make_row(2)], CASES)

    assert [row.correccion for row in graded] == [None, Grade.CORRECT]
    assert script.unread == []


def test_q_stops_and_keeps_what_was_graded() -> None:
    script = Script("c", "", "q", "i", "never read")

    graded = grade(script, [make_row(1), make_row(2), make_row(3)], CASES)

    assert [row.correccion for row in graded] == [Grade.CORRECT, None, None]
    assert script.unread == ["i", "never read"]


def test_the_end_of_input_stops_like_q() -> None:
    script = Script("c", "")

    graded = grade(script, [make_row(1), make_row(2)], CASES)

    assert [row.correccion for row in graded] == [Grade.CORRECT, None]


def test_the_end_of_input_after_a_grade_keeps_that_grade() -> None:
    script = Script("i")

    graded = grade(script, [make_row(1)], CASES)

    assert graded[0].correccion is Grade.INCORRECT
    assert graded[0].justificacion == ""


def test_saves_after_every_answer_and_when_quitting() -> None:
    saved: list[list[Grade | None]] = []
    script = Script("c", "", "s", "p", "nota", "q")
    rows = [make_row(1), make_row(2), make_row(3), make_row(1, modelo="other/omega-7")]

    grade_interactively(
        rows,
        CASES,
        input_fn=script.read,
        output_fn=script.show,
        shuffle_seed=None,
        on_save=lambda current: saved.append([row.correccion for row in current]),
    )

    assert saved == [
        [Grade.CORRECT, None, None, None],
        [Grade.CORRECT, None, Grade.PARTIAL, None],
        [Grade.CORRECT, None, Grade.PARTIAL, None],
    ]


def test_a_later_session_resumes_with_the_answers_still_ungraded() -> None:
    rows = [make_row(1), make_row(2), make_row(3)]
    first = grade(Script("c", "", "q"), rows, CASES)
    script = Script("p", "", "i", "")

    second = grade(script, first, CASES)

    assert "Entrada de prueba 1" not in script.screen
    assert [row.correccion for row in second] == [Grade.CORRECT, Grade.PARTIAL, Grade.INCORRECT]
    assert script.unread == []


def test_graded_answers_are_shown_again_only_when_asked() -> None:
    rows = [make_row(1, correccion=Grade.CORRECT, justificacion="antes"), make_row(2)]
    script = Script("i", "ahora", "s")

    graded = grade(script, rows, CASES, only_missing=False)

    assert (graded[0].correccion, graded[0].justificacion) == (Grade.INCORRECT, "ahora")
    assert graded[1].correccion is None


def test_a_failed_call_is_not_offered_and_the_grader_is_told_how_many_were_skipped() -> None:
    failure = "[ERROR: OpenRouter rejected the request (HTTP 404: hidden/model-slug not found)]"
    rows = [make_row(1, respuesta=failure), make_row(2)]
    script = Script("c", "")

    graded = grade(script, rows, CASES)

    assert [row.correccion for row in graded] == [None, Grade.CORRECT]
    assert "model-slug" not in script.screen
    assert "Failed calls skipped: 1 (there is no answer to grade)." in script.shown
    assert script.shown[-1] == "Graded this session: 1. Left to grade: 0."


def test_only_failed_calls_means_nothing_to_grade() -> None:
    script = Script()

    grade(script, [make_row(1, respuesta="[ERROR: timeout]")], CASES)

    assert script.shown == [
        "Failed calls skipped: 1 (there is no answer to grade).",
        "Nothing to grade: every answer that can be graded already has a grade.",
    ]


def test_answers_without_a_case_are_not_offered() -> None:
    rows = [make_row(99), make_row(2)]
    script = Script("c", "")

    graded = grade(script, rows, CASES)

    assert [row.correccion for row in graded] == [None, Grade.CORRECT]
    assert "Left to grade: 0" in script.shown[-1]
    assert script.unread == []


def test_says_so_when_there_is_nothing_to_grade() -> None:
    script = Script()

    graded = grade(script, [make_row(1, correccion=Grade.CORRECT)], CASES)

    assert graded[0].correccion is Grade.CORRECT
    assert script.prompts == []
    assert "Nothing to grade" in script.screen


def test_the_judge_columns_and_the_given_rows_are_left_as_they_were() -> None:
    rows = [make_row(1), make_row(2)]
    before = [row.model_copy() for row in rows]

    graded = grade(Script("c", "nota", "i", ""), rows, CASES)

    assert rows == before
    assert [(row.correccion_juez, row.justificacion_juez) for row in graded] == [
        (Grade.INCORRECT, "nota-del-juez-sentinel"),
        (Grade.INCORRECT, "nota-del-juez-sentinel"),
    ]


def test_tells_how_many_answers_were_graded_and_how_many_are_left() -> None:
    script = Script("c", "", "q")

    grade(script, [make_row(1), make_row(2), make_row(3)], CASES)

    assert "Graded this session: 1" in script.shown[-1]
    assert "Left to grade: 2" in script.shown[-1]
