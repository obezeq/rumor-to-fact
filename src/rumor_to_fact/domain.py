"""Pure domain model: test cases, evaluated models, grades and result rows.

Field names that end up as CSV columns stay in Spanish because the assignment
fixes the column names of ``casos.csv`` and ``resultados.csv``.
"""

import re
from enum import StrEnum
from typing import Literal, Self

from pydantic import BaseModel, Field, model_validator

type RowKey = tuple[int, str, int]
type ReasoningEffort = Literal["none", "minimal", "low", "medium", "high"]


class Grade(StrEnum):
    """Grade given to one model answer, by the human grader or by the judge model."""

    CORRECT = "correcta"
    PARTIAL = "parcialmente correcta"
    INCORRECT = "incorrecta"


class ModelKind(StrEnum):
    """The three kinds of model the assignment asks to compare."""

    LARGE_COMMERCIAL = "large_commercial"
    OPEN_WEIGHTS = "open_weights"
    SMALL = "small"


class Case(BaseModel, frozen=True):
    """One row of ``casos.csv``: a hand-written test case and its grading criterion."""

    id: int
    entrada: str
    respuesta_esperada: str
    criterio: str
    fenomeno: str


class ModelSpec(BaseModel, frozen=True):
    """An evaluated model as declared in ``config/evaluation.toml``."""

    id: str
    label: str
    kind: ModelKind
    vendor: str
    region: str


class RunParams(BaseModel, frozen=True):
    """Request parameters shared by every evaluated model, so the comparison is fair.

    Attributes:
        temperature: The sampling temperature.
        max_tokens: The limit on generated tokens, hidden reasoning included.
        seed: The sampling seed of the first repetition; None sends no seed.
        repetitions: How many times each case is sent to each model.
        reasoning_effort: One reasoning setting sent to every model; None sends none, so
            each model reasons with its own default.
        require_parameters: Ask the provider to reject a request it cannot honour in
            full, instead of ignoring the parameters it does not support.
    """

    temperature: float = Field(default=0.0, ge=0.0)
    max_tokens: int = Field(default=700, gt=0)
    seed: int | None = 7
    repetitions: int = Field(default=1, ge=1)
    reasoning_effort: ReasoningEffort | None = None
    require_parameters: bool = True

    @model_validator(mode="after")
    def _repetitions_need_a_seed(self) -> Self:
        """Reject repetitions that would be the same request, answered once by the cache."""
        if self.seed is None and self.repetitions > 1:
            raise ValueError("repetitions above 1 need a seed, so that each one is distinct")
        return self


class ResultRow(BaseModel):
    """One row of ``resultados.csv``: a model answer plus its human and judge grades."""

    id: int
    modelo: str
    tipo_modelo: str
    repeticion: int = Field(default=1, ge=1)
    respuesta: str
    correccion: Grade | None = None
    justificacion: str = ""
    correccion_juez: Grade | None = None
    justificacion_juez: str = ""
    ejecucion: str = ""

    @property
    def key(self) -> RowKey:
        """The identity of the row: its case, its model and its repetition."""
        return (self.id, self.modelo, self.repeticion)


DRY_RUN_PREFIX = "[DRY RUN]"

_ERROR_CELL = re.compile(r"\[ERROR: [^\n]*\]")


def error_answer(reason: str) -> str:
    """Return the cell that records a failed call: ``[ERROR: reason]`` on one line."""
    return f"[ERROR: {' '.join(reason.split())}]"


def is_error_answer(answer: str) -> bool:
    """Tell whether an answer cell holds the marker of a failed call, not a model answer.

    Only the exact format of ``error_answer`` counts: one line that starts with
    ``[ERROR: `` and ends with ``]``. A model answer that merely begins with that text
    and goes on is a real answer.
    """
    return _ERROR_CELL.fullmatch(answer.strip()) is not None


def is_placeholder_answer(answer: str) -> bool:
    """Tell whether an answer cell holds a dry-run placeholder, not a model answer."""
    return answer.lstrip().startswith(DRY_RUN_PREFIX)


def is_model_answer(answer: str) -> bool:
    """Tell whether an answer cell holds text a model wrote: no failure, no placeholder."""
    return not is_error_answer(answer) and not is_placeholder_answer(answer)


CASE_COLUMNS = ["id", "entrada", "respuesta_esperada", "criterio", "fenomeno"]
RESULT_COLUMNS = [
    "id",
    "modelo",
    "tipo_modelo",
    "repeticion",
    "respuesta",
    "correccion",
    "justificacion",
    "correccion_juez",
    "justificacion_juez",
    "ejecucion",
]
