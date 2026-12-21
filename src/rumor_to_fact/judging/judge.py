"""The judge use case: ask a model to grade answers and read its verdict strictly.

A verdict is accepted only when it carries one of the three grade labels. Anything else
is recorded as unparsed and left without a grade; the judge's text is never guessed into
a grade.
"""

import json
import re
import unicodedata
from collections.abc import Callable, Collection, Iterator
from dataclasses import dataclass
from datetime import UTC, datetime
from typing import Any

from pydantic import BaseModel

from rumor_to_fact.domain import Case, Grade, ResultRow, is_model_answer
from rumor_to_fact.judging.prompts import build_judge_messages, verdict_response_format
from rumor_to_fact.llm.base import ChatClient, ChatRequest, ChatResult, LLMError
from rumor_to_fact.settings import JudgeConfig
from rumor_to_fact.storage.raw_log import RawLog

UNPARSED_MARKER = "[UNPARSED]"
FAILED_MARKER = "[ERROR]"

_EXCERPT_LENGTH = 300
_NOT_A_LETTER = re.compile(r"[\W_]+")
_GRADE_KEY = "grade"
_FORMAT_REJECTION_STATUSES = frozenset({400, 422})
_FORMAT_REJECTION_HINTS = ("response_format", "structured", "json_schema", "json schema")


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

    Only objects at the top level of the reply count. A reply with a malformed object is
    refused as a whole and never searched for an object inside it: a judge that quotes an
    answer without escaping its quotes would otherwise hand the grade to that answer.

    Raises:
        JudgeParseError: If there is no such object, if an object is malformed, if a grade
            is not one of the three labels, or if the reply holds different grades,
            whether in two objects or under two keys of one object.
    """
    verdicts = [_to_verdict(record) for record in _grade_records(text)]
    if not verdicts:
        raise JudgeParseError("the reply holds no JSON object with a grade key")
    if len({verdict.grade for verdict in verdicts}) > 1:
        raise JudgeParseError("the reply holds verdicts with different grades")
    return verdicts[0]


def rows_to_judge(
    rows: list[ResultRow], cases: list[Case], *, only_missing: bool = True
) -> list[ResultRow]:
    """Return the rows a judge run would send, in order.

    A row is left out when its answer is an error marker or a dry-run placeholder, when
    its case is not in ``cases`` or, with ``only_missing``, when it already has a judge
    grade.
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
    on_judged: Callable[[ResultRow], None] | None = None,
    raw_log: RawLog | None = None,
    run_id: str = "",
) -> list[ResultRow]:
    """Grade the answers with the judge model and return the rows with its columns filled.

    Only the two judge columns change; the author's grade and justification are copied as
    they are, and the rows passed in are not modified. The judge sees the case and the
    answer, never the model that wrote it. A reply without a readable verdict leaves the
    grade empty with a note that starts with ``UNPARSED_MARKER``, and a call that fails
    for any reason leaves it empty with a note that starts with ``FAILED_MARKER``, so
    one bad row never stops the run and both are asked again next time.

    Args:
        rows: The result rows, graded or not.
        cases: The test cases the rows refer to.
        client: The chat client used to reach the judge model.
        judge: The judge model, its prompt variant and its sampling parameters.
        only_missing: Skip rows that already have a judge grade.
        on_progress: Called after each judged row with the rows done and the total.
        on_judged: Called with each row as soon as it is judged, so the caller can save
            the grades obtained before the run ends.
        raw_log: Where to append one record per exchange with the judge: the request, the
            full reply and what was read from it.
        run_id: Identifier stored in each raw record.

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
        exchange = asker.ask(cases_by_id[row.id], row.respuesta)
        reading = _read(exchange)
        if raw_log is not None:
            raw_log.append(_raw_record(run_id, row, judge, exchange, reading))
        judged.append(row.model_copy(update=reading.columns))
        done += 1
        if on_judged is not None:
            on_judged(judged[-1])
        if on_progress is not None:
            on_progress(done, total)
    return judged


@dataclass(frozen=True)
class _Exchange:
    """One question to the judge: the last request sent and its result or its failure."""

    request: ChatRequest
    result: ChatResult | None = None
    error: str | None = None
    status: int | None = None


@dataclass(frozen=True)
class _Reading:
    """What was read from an exchange: the judge columns and how the reading went."""

    outcome: str
    columns: dict[str, object]


class _Asker:
    """Sends judge requests, asking for structured output while the provider accepts it."""

    def __init__(self, client: ChatClient, judge: JudgeConfig) -> None:
        self._client = client
        self._judge = judge
        self._structured = True

    def ask(self, case: Case, answer: str) -> _Exchange:
        """Ask the judge about ``answer`` and return the exchange; it never raises.

        Only a provider that rejects the structured-output request itself (HTTP 400 or
        422 naming the response format) gets the request again as a plain one. When the
        plain one works, the provider is taken not to support structured output and the
        following requests are sent plain from the start. Any other failure, such as a
        rate limit, fails this row alone and leaves the mode as it is, so one transient
        error cannot switch the rest of the run to plain replies.
        """
        request = self._request(case, answer, structured=self._structured)
        exchange = self._send(request)
        if exchange.result is not None or not _rejects_the_format(exchange, request):
            return exchange
        plain = self._send(self._request(case, answer, structured=False))
        if plain.result is not None:
            self._structured = False
        return plain

    def _request(self, case: Case, answer: str, *, structured: bool) -> ChatRequest:
        version = self._judge.prompt_version
        return ChatRequest(
            model=self._judge.model,
            messages=build_judge_messages(case, answer, version),
            temperature=self._judge.temperature,
            max_tokens=self._judge.max_tokens,
            response_format=verdict_response_format(version) if structured else None,
        )

    def _send(self, request: ChatRequest) -> _Exchange:
        try:
            return _Exchange(request, result=self._client.complete(request))
        except LLMError as failure:
            return _Exchange(request, error=str(failure), status=failure.status)
        except Exception as failure:
            return _Exchange(request, error=f"unexpected {type(failure).__name__}")


def _is_pending(row: ResultRow, known_cases: Collection[int], only_missing: bool) -> bool:
    if row.id not in known_cases or not is_model_answer(row.respuesta):
        return False
    return row.correccion_juez is None or not only_missing


def _read(exchange: _Exchange) -> _Reading:
    """Turn an exchange into the judge columns; a grade only when the verdict is readable."""
    if exchange.result is None:
        return _Reading("failed", _ungraded(FAILED_MARKER, exchange.error or ""))
    try:
        verdict = parse_verdict(exchange.result.text)
    except JudgeParseError:
        return _Reading("unparsed", _ungraded(UNPARSED_MARKER, exchange.result.text))
    return _Reading(
        "graded", {"correccion_juez": verdict.grade, "justificacion_juez": verdict.reason}
    )


def _ungraded(marker: str, detail: str) -> dict[str, object]:
    excerpt = _one_line(detail)[:_EXCERPT_LENGTH]
    return {"correccion_juez": None, "justificacion_juez": f"{marker} {excerpt}".rstrip()}


def _raw_record(
    run_id: str, row: ResultRow, judge: JudgeConfig, exchange: _Exchange, reading: _Reading
) -> dict[str, Any]:
    """Build the evidence of one exchange; ``model`` is the judge, as in a run's records."""
    grade = reading.columns["correccion_juez"]
    record: dict[str, Any] = {
        "run_id": run_id,
        "timestamp": datetime.now(UTC).isoformat(timespec="seconds"),
        "model": judge.model,
        "prompt_version": judge.prompt_version,
        "case_id": row.id,
        "answer_model": row.modelo,
        "repetition": row.repeticion,
        "request": exchange.request.model_dump(mode="json"),
        "response_text": None,
        "outcome": reading.outcome,
        "grade": grade.value if isinstance(grade, Grade) else None,
        "error": exchange.error,
    }
    result = exchange.result
    if result is not None:
        record.update(
            response_text=result.text,
            served_model=result.model,
            provider=result.provider,
            finish_reason=result.finish_reason,
            usage={
                "prompt_tokens": result.prompt_tokens,
                "completion_tokens": result.completion_tokens,
                "cost_usd": result.cost_usd,
            },
            latency_ms=result.latency_ms,
            cached=result.cached,
            response=result.raw,
        )
    return record


def _grade_records(text: str) -> Iterator[dict[str, object]]:
    """Yield every top-level JSON object in ``text`` that has a grade key, keys lowercased.

    Raises:
        JudgeParseError: If an object is malformed. Its inside is never searched.
    """
    decoder = json.JSONDecoder(object_pairs_hook=_record)
    position = text.find("{")
    while position != -1:
        try:
            record, end = decoder.raw_decode(text, position)
        except json.JSONDecodeError:
            raise JudgeParseError("the reply holds a malformed JSON object") from None
        if _GRADE_KEY in record:
            yield record
        position = text.find("{", end)


def _record(pairs: list[tuple[str, object]]) -> dict[str, object]:
    """Build an object with lowercased keys, refusing two different grades in one object."""
    record: dict[str, object] = {}
    for key, value in pairs:
        name = key.strip().casefold()
        if name == _GRADE_KEY and name in record and record[name] != value:
            raise JudgeParseError("the reply gives two different grades in one object")
        record[name] = value
    return record


def _rejects_the_format(exchange: _Exchange, request: ChatRequest) -> bool:
    """Tell whether a structured request failed because the provider refuses the format."""
    if request.response_format is None or exchange.status not in _FORMAT_REJECTION_STATUSES:
        return False
    message = (exchange.error or "").casefold()
    return any(hint in message for hint in _FORMAT_REJECTION_HINTS)


def _to_verdict(record: dict[str, object]) -> JudgeVerdict:
    label = record[_GRADE_KEY]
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
