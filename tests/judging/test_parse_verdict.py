import pytest

from rumor_to_fact.domain import Grade
from rumor_to_fact.judging.judge import JudgeParseError, JudgeVerdict, parse_verdict


@pytest.mark.parametrize("grade", list(Grade))
def test_reads_a_raw_json_verdict(grade: Grade) -> None:
    text = f'{{"grade": "{grade.value}", "reason": "Cumple la condición."}}'

    assert parse_verdict(text) == JudgeVerdict(grade=grade, reason="Cumple la condición.")


@pytest.mark.parametrize(
    "text",
    [
        '```json\n{"grade": "incorrecta", "reason": "No cumple."}\n```',
        '```\n{"grade": "incorrecta", "reason": "No cumple."}\n```',
        '  \n{"grade": "incorrecta", "reason": "No cumple."}\n\n',
        'Here is my verdict:\n{"grade": "incorrecta", "reason": "No cumple."}\nHope it helps.',
        '{\n  "reason": "No cumple.",\n  "grade": "incorrecta"\n}',
        '{"analysis": "1. Pide {azul}.", "grade": "incorrecta", "reason": "No cumple."}',
        '{"Grade": "incorrecta", "REASON": "No cumple."}',
        'Uso llaves {así} antes. {"grade": "incorrecta", "reason": "No cumple."}',
        '{"note": "draft"}\n{"grade": "incorrecta", "reason": "No cumple."}',
    ],
)
def test_finds_the_verdict_object_wherever_it_is(text: str) -> None:
    assert parse_verdict(text) == JudgeVerdict(grade=Grade.INCORRECT, reason="No cumple.")


@pytest.mark.parametrize(
    ("label", "grade"),
    [
        ("Correcta", Grade.CORRECT),
        ("  CORRECTA  ", Grade.CORRECT),
        ("correcta.", Grade.CORRECT),
        ("«correcta»", Grade.CORRECT),
        ("Parcialmente Correcta", Grade.PARTIAL),
        ("parcialmente  correcta", Grade.PARTIAL),
        ("parcialmente_correcta", Grade.PARTIAL),
        ("parcialmente-correcta", Grade.PARTIAL),
        ("PARCIALMENTE CORRECTA", Grade.PARTIAL),
        ("incorrécta", Grade.INCORRECT),
        ("Íncorrecta", Grade.INCORRECT),
    ],
)
def test_accepts_a_label_written_with_other_case_accents_or_spacing(
    label: str, grade: Grade
) -> None:
    assert parse_verdict(f'{{"grade": "{label}", "reason": "x"}}').grade is grade


def test_a_missing_reason_is_an_empty_reason() -> None:
    assert parse_verdict('{"grade": "correcta"}') == JudgeVerdict(grade=Grade.CORRECT, reason="")


def test_the_reason_is_kept_on_one_line() -> None:
    verdict = parse_verdict('{"grade": "correcta", "reason": "  Primera línea.\\n\\nSegunda.  "}')

    assert verdict.reason == "Primera línea. Segunda."


def test_repeated_objects_with_the_same_grade_are_one_verdict() -> None:
    text = '{"grade": "correcta", "reason": "uno"} {"grade": "Correcta", "reason": "dos"}'

    assert parse_verdict(text) == JudgeVerdict(grade=Grade.CORRECT, reason="uno")


@pytest.mark.parametrize(
    "text",
    [
        "",
        "   ",
        "La respuesta es correcta.",
        "grade: correcta",
        "correcta",
        '{"grade": "correct", "reason": "English label"}',
        '{"grade": "partially correct", "reason": "English label"}',
        '{"grade": "regular", "reason": "unknown label"}',
        '{"grade": "parcial", "reason": "shortened label"}',
        '{"grade": "no correcta", "reason": "negated label"}',
        '{"grade": "correcta o incorrecta", "reason": "two labels"}',
        '{"grade": "", "reason": "empty label"}',
        '{"grade": null, "reason": "no label"}',
        '{"grade": 1, "reason": "a number"}',
        '{"grade": ["correcta"], "reason": "a list"}',
        '{"reason": "no grade key"}',
        '{"verdict": {"score": 1}}',
        '["correcta", "razón"]',
        '{"analysis": "1. Pide azul.", "grade": "correcta", "reason": "trunca',
        '{"grade": "correcta", "reason": "a"} {"grade": "incorrecta", "reason": "b"}',
    ],
)
def test_refuses_to_guess_a_grade(text: str) -> None:
    with pytest.raises(JudgeParseError):
        parse_verdict(text)
