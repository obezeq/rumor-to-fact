"""The judge use case: ask a model to grade answers and read its verdict strictly.

A verdict is accepted only when it carries one of the three grade labels. Anything else
is recorded as unparsed and left without a grade; the judge's text is never guessed into
a grade.
"""

import json
import re
import unicodedata
from collections.abc import Callable, Collection, Iterator
from typing import Any

from pydantic import BaseModel

from rumor_to_fact.domain import Case, Grade, ResultRow
from rumor_to_fact.judging.prompts import build_judge_messages, verdict_response_format
from rumor_to_fact.llm.base import ChatClient, ChatMessage, ChatRequest, LLMError
from rumor_to_fact.settings import JudgeConfig

ERROR_PREFIX = "[ERROR"
UNPARSED_MARKER = "[UNPARSED]"
FAILED_MARKER = "[ERROR]"

_EXCERPT_LENGTH = 300
_NOT_A_LETTER = re.compile(r"[\W_]+")


class JudgeParseError(Exception):
    """The judge's reply does not hold a verdict with one of the three grade labels."""


class JudgeVerdict(BaseModel, frozen=True):
    """What the judge decided about one answer."""

    grade: Grade
    reason: str


def parse_verdict(text: str) -> JudgeVerdict:
    """Read the verdict from a judge reply.

    The reply should be a JSON object with the keys ``grade`` and ``reason``. The object
    is also found inside code fences or surrounding prose, key names are matched ignoring
    case, and the label is matched ignoring case, accents, punctuation and spacing. Extra
    keys, such as the analysis of the reasoning variant, are ignored.

    Raises:
        JudgeParseError: If there is no such object, if its grade is not one of the
            three labels, or if the reply holds objects with different grades.
    """
    verdicts = [_to_verdict(record) for record in _grade_records(text)]
    if not verdicts:
        raise JudgeParseError("the reply holds no JSON object with a grade key")
    if len({verdict.grade for verdict in verdicts}) > 1:
        raise JudgeParseError("the reply holds verdicts with different grades")
    return verdicts[0]


def is_error_answer(answer: str) -> bool:
    """Tell whether ``answer`` is the marker recorded when a model gave no answer.

    Such a row holds no text for the judge to grade.
    """
    return answer.lstrip().startswith(ERROR_PREFIX)


def rows_to_judge(
    rows: list[ResultRow], cases: list[Case], *, only_missing: bool = True
) -> list[ResultRow]:
    """Return the rows a judge run would send, in order.

    A row is left out when its answer is an error marker, when its case is not in
    ``cases`` or, with ``only_missing``, when it already has a judge grade.
    """
    known = {case.id for case in cases}
    return [row for row in rows if _is_pending(row, known, only_missing)]


def judge_rows(
    rows: list[ResultRow],
    cases: list[Case],
    client: ChatClient,
    judge: JudgeConfig,
    *,
    only_missing: bool = True,
    on_progress: Callable[[int, int], None] | None = None,
) -> list[ResultRow]:
    """Grade the answers with the judge model and return the rows with its columns filled.

    Only the two judge columns change; the author's grade and justification are copied as
    they are, and the rows passed in are not modified. The judge sees the case and the
    answer, never the model that wrote it. A reply without a readable verdict leaves the
    grade empty with a note that starts with ``UNPARSED_MARKER``, and a failed call leaves
    it empty with a note that starts with ``FAILED_MARKER``, so one bad row never stops
    the run and both are tried again next time.

    Args:
        rows: The result rows, graded or not.
        cases: The test cases the rows refer to.
        client: The chat client used to reach the judge model.
        judge: The judge model, its prompt variant and its sampling parameters.
        only_missing: Skip rows that already have a judge grade.
        on_progress: Called after each judged row with the rows done and the total.

    Raises:
        JudgePromptError: If the prompt variant named in ``judge`` does not exist.
    """
    cases_by_id = {case.id: case for case in cases}
    total = len(rows_to_judge(rows, cases, only_missing=only_missing))
    asker = _Asker(client, judge)
    judged: list[ResultRow] = []
    done = 0
    for row in rows:
        if not _is_pending(row, cases_by_id.keys(), only_missing):
            judged.append(row.model_copy())
            continue
        judged.append(
            row.model_copy(update=_judge_columns(asker, cases_by_id[row.id], row.respuesta))
        )
        done += 1
        if on_progress is not None:
            on_progress(done, total)
    return judged


class _Asker:
    """Sends judge requests, asking for structured output while the provider accepts it."""

    def __init__(self, client: ChatClient, judge: JudgeConfig) -> None:
        self._client = client
        self._judge = judge
        self._structured = True

    def ask(self, case: Case, answer: str) -> str:
        """Return the judge's reply about ``answer``.

        A request for structured output that fails is sent again as a plain request.
        When the plain one works, the provider is taken not to support structured
        output and the following requests are sent plain from the start.
        """
        version = self._judge.prompt_version
        messages = build_judge_messages(case, answer, version)
        if not self._structured:
            return self._complete(messages, None)
        try:
            return self._complete(messages, verdict_response_format(version))
        except LLMError:
            text = self._complete(messages, None)
            self._structured = False
            return text

    def _complete(
        self, messages: tuple[ChatMessage, ...], response_format: dict[str, Any] | None
    ) -> str:
        request = ChatRequest(
            model=self._judge.model,
            messages=messages,
            temperature=self._judge.temperature,
            max_tokens=self._judge.max_tokens,
            response_format=response_format,
        )
        return self._client.complete(request).text


def _is_pending(row: ResultRow, known_cases: Collection[int], only_missing: bool) -> bool:
    if row.id not in known_cases or is_error_answer(row.respuesta):
        return False
    return row.correccion_juez is None or not only_missing


def _judge_columns(asker: _Asker, case: Case, answer: str) -> dict[str, object]:
    try:
        reply = asker.ask(case, answer)
    except LLMError as error:
        return _ungraded(FAILED_MARKER, str(error))
    try:
        verdict = parse_verdict(reply)
    except JudgeParseError:
        return _ungraded(UNPARSED_MARKER, reply)
    return {"correccion_juez": verdict.grade, "justificacion_juez": verdict.reason}


def _ungraded(marker: str, detail: str) -> dict[str, object]:
    excerpt = _one_line(detail)[:_EXCERPT_LENGTH]
    return {"correccion_juez": None, "justificacion_juez": f"{marker} {excerpt}".rstrip()}


def _grade_records(text: str) -> Iterator[dict[str, object]]:
    """Yield every top-level JSON object in ``text`` that has a grade key, keys lowercased."""
    decoder = json.JSONDecoder()
    position = text.find("{")
    while position != -1:
        try:
            value, end = decoder.raw_decode(text, position)
        except json.JSONDecodeError:
            end = position + 1
        else:
            if isinstance(value, dict):
                record = {str(key).strip().casefold(): item for key, item in value.items()}
                if "grade" in record:
                    yield record
        position = text.find("{", end)


def _to_verdict(record: dict[str, object]) -> JudgeVerdict:
    label = record["grade"]
    if not isinstance(label, str):
        raise JudgeParseError(f"the grade is not a text label: {label!r}")
    try:
        grade = Grade(_plain(label))
    except ValueError:
        raise JudgeParseError(f"unknown grade label: {label!r}") from None
    reason = record.get("reason")
    return JudgeVerdict(grade=grade, reason="" if reason is None else _one_line(str(reason)))


def _plain(label: str) -> str:
    """Lowercase a label, drop its accents and reduce punctuation and spacing to spaces."""
    decomposed = unicodedata.normalize("NFKD", label.casefold())
    letters = "".join(char for char in decomposed if not unicodedata.combining(char))
    return " ".join(_NOT_A_LETTER.sub(" ", letters).split())


def _one_line(text: str) -> str:
    return " ".join(text.split())
