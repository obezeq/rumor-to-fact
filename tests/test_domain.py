import pytest
from pydantic import ValidationError

from rumor_to_fact.domain import (
    CASE_COLUMNS,
    DRY_RUN_PREFIX,
    RESULT_COLUMNS,
    Case,
    Grade,
    ModelKind,
    ModelSpec,
    ResultRow,
    RunParams,
    is_error_answer,
    is_placeholder_answer,
)


def make_case() -> Case:
    return Case(
        id=1,
        entrada="Escribe: «canción añeja»",
        respuesta_esperada="CANCIÓN AÑEJA",
        criterio="Criterio de prueba.",
        fenomeno="demo",
    )


def test_grade_labels_are_the_spanish_labels_required_by_the_assignment() -> None:
    assert [grade.value for grade in Grade] == [
        "correcta",
        "parcialmente correcta",
        "incorrecta",
    ]


def test_model_kinds_cover_the_three_required_types() -> None:
    assert {kind.value for kind in ModelKind} == {"large_commercial", "open_weights", "small"}


def test_case_columns_match_the_case_fields() -> None:
    assert CASE_COLUMNS == ["id", "entrada", "respuesta_esperada", "criterio", "fenomeno"]
    assert list(Case.model_fields) == CASE_COLUMNS


def test_result_columns_match_the_result_row_fields() -> None:
    assert RESULT_COLUMNS == [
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
    assert list(ResultRow.model_fields) == RESULT_COLUMNS


def test_case_is_immutable() -> None:
    case = make_case()
    with pytest.raises(ValidationError):
        case.entrada = "otra"  # type: ignore[misc]


def test_model_spec_parses_its_kind_from_the_config_value() -> None:
    spec = ModelSpec.model_validate(
        {
            "id": "vendor/model",
            "label": "Model",
            "kind": "open_weights",
            "vendor": "Vendor",
            "region": "Europe",
        }
    )
    assert spec.kind is ModelKind.OPEN_WEIGHTS


def test_run_params_default_to_the_shared_fair_comparison_values() -> None:
    params = RunParams()
    assert (params.temperature, params.max_tokens, params.seed, params.repetitions) == (
        0.0,
        700,
        7,
        1,
    )


@pytest.mark.parametrize(
    "overrides",
    [{"temperature": -0.1}, {"max_tokens": 0}, {"repetitions": 0}],
)
def test_run_params_reject_values_no_model_can_run_with(overrides: dict[str, float]) -> None:
    with pytest.raises(ValidationError):
        RunParams.model_validate(overrides)


def test_result_row_starts_ungraded() -> None:
    row = ResultRow(id=1, modelo="vendor/model", tipo_modelo="small", respuesta="texto")
    assert row.repeticion == 1
    assert row.correccion is None
    assert row.correccion_juez is None
    assert (row.justificacion, row.justificacion_juez, row.ejecucion) == ("", "", "")


def test_result_row_accepts_a_grade() -> None:
    row = ResultRow(
        id=1,
        modelo="vendor/model",
        tipo_modelo="small",
        respuesta="texto",
        correccion=Grade.PARTIAL,
    )
    assert row.correccion is Grade.PARTIAL


@pytest.mark.parametrize(
    "answer",
    ["[ERROR: empty response]", "[ERROR: HTTP 429: slow down [retry]]", "  [ERROR: timeout]\n"],
)
def test_an_answer_in_the_exact_marker_format_is_an_error(answer: str) -> None:
    assert is_error_answer(answer)


@pytest.mark.parametrize(
    "answer",
    [
        "",
        "Una respuesta.",
        "Error: no lo sé",
        "Un texto donde [ERROR] no es un marcador",
        "[ERROR] sin dos puntos",
        "[ERROR: es el título]\ny el texto sigue en otra línea",
        "[ERROR: es el principio] de una respuesta de verdad",
    ],
)
def test_any_other_text_is_a_real_answer(answer: str) -> None:
    assert not is_error_answer(answer)


def test_a_dry_run_placeholder_is_recognised() -> None:
    assert is_placeholder_answer(f"{DRY_RUN_PREFIX} No request was sent.")
    assert is_placeholder_answer(f"  {DRY_RUN_PREFIX} x")
    assert not is_placeholder_answer("Una respuesta que cita [DRY RUN] más adelante.")
    assert not is_placeholder_answer("[ERROR: timeout]")


def test_a_result_row_is_identified_by_case_model_and_repetition() -> None:
    row = ResultRow(id=3, modelo="vendor/model", tipo_modelo="small", repeticion=2, respuesta="x")

    assert row.key == (3, "vendor/model", 2)


def test_run_params_require_the_supported_parameters_and_set_no_reasoning_by_default() -> None:
    params = RunParams()

    assert params.require_parameters is True
    assert params.reasoning_effort is None


def test_run_params_accept_a_shared_reasoning_effort() -> None:
    assert RunParams(reasoning_effort="low").reasoning_effort == "low"
    with pytest.raises(ValidationError):
        RunParams.model_validate({"reasoning_effort": "enormous"})


def test_repetitions_without_a_seed_are_rejected() -> None:
    with pytest.raises(ValidationError, match="seed"):
        RunParams(seed=None, repetitions=2)
    assert RunParams(seed=None, repetitions=1).seed is None
