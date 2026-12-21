"""Pure domain model: test cases, evaluated models, grades and result rows.

Field names that end up as CSV columns stay in Spanish because the assignment
fixes the column names of ``casos.csv`` and ``resultados.csv``.
"""

from enum import StrEnum

from pydantic import BaseModel, Field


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
    """Sampling parameters shared by every evaluated model, so the comparison is fair."""

    temperature: float = Field(default=0.0, ge=0.0)
    max_tokens: int = Field(default=700, gt=0)
    seed: int | None = 7
    repetitions: int = Field(default=1, ge=1)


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


ERROR_MARKER = "[ERROR"


def is_error_answer(answer: str) -> bool:
    """Tell whether an answer cell holds the marker of a failed call, not a model answer.

    The runner writes ``[ERROR: reason]`` when a model fails or returns no text.
    """
    return answer.lstrip().startswith(ERROR_MARKER)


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
