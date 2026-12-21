import pytest

from rumor_to_fact.grading.answers import is_error_answer


@pytest.mark.parametrize("answer", ["[ERROR] timeout", "[ERROR: empty response]", "  [ERROR] x"])
def test_an_answer_that_starts_with_the_error_marker_is_an_error(answer: str) -> None:
    assert is_error_answer(answer)


@pytest.mark.parametrize(
    "answer", ["", "Una respuesta.", "Error: no lo sé", "Dijo [ERROR] al final"]
)
def test_any_other_text_is_a_real_answer(answer: str) -> None:
    assert not is_error_answer(answer)
