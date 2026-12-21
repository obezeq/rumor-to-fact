"""Which answers can be graded, by the author or by the judge."""

ERROR_PREFIX = "[ERROR"


def is_error_answer(answer: str) -> bool:
    """Tell whether ``answer`` is the marker recorded when a model gave no answer.

    Such a row holds no text to grade, so neither the author nor the judge grades it.
    """
    return answer.lstrip().startswith(ERROR_PREFIX)
