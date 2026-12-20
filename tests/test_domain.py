import pytest
from pydantic import ValidationError

from rumor_to_fact.domain import (
    CASE_COLUMNS,
    RESULT_COLUMNS,
    Case,
    Grade,
    ModelKind,
    ModelSpec,
    ResultRow,
    RunParams,
)


def make_case() -> Case:
    return Case(
        id=1,
        entrada="Traduce: «habría dimitido»",
        respuesta_esperada="reportedly resigned",
        criterio="Lleva marca reportativa.",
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
