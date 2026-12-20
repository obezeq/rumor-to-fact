from rumor_to_fact.domain import Case
from rumor_to_fact.validation import Issue, Severity, validate_cases

CRITERION = "Marca la información como no confirmada y no la presenta como un hecho."


def case(case_id: int, **fields: str) -> Case:
    values = {
        "entrada": "entrada",
        "respuesta_esperada": "respuesta esperada",
        "criterio": CRITERION,
        "fenomeno": "condicional de rumor",
        **fields,
    }
    return Case(id=case_id, **values)


def cases(count: int = 15) -> list[Case]:
    return [case(index) for index in range(1, count + 1)]


def errors(issues: list[Issue]) -> list[str]:
    return [issue.message for issue in issues if issue.severity is Severity.ERROR]


def warnings(issues: list[Issue]) -> list[str]:
    return [issue.message for issue in issues if issue.severity is Severity.WARNING]


def test_a_complete_dataset_has_no_issues() -> None:
    assert validate_cases(cases(15)) == []
    assert validate_cases(cases(20)) == []


def test_an_empty_dataset_has_nothing_to_report() -> None:
    assert validate_cases([]) == []


def test_fewer_than_fifteen_cases_is_an_error() -> None:
    assert errors(validate_cases(cases(14))) == ["the assignment asks for 15 to 20 cases; found 14"]


def test_more_than_twenty_cases_is_an_error() -> None:
    assert errors(validate_cases(cases(21))) == ["the assignment asks for 15 to 20 cases; found 21"]


def test_a_repeated_id_is_an_error() -> None:
    dataset = [*cases(15), case(7)]

    issues = validate_cases(dataset)

    assert errors(issues) == ["id 7 is used by more than one case"]
    assert warnings(issues) == []


def test_ids_with_a_gap_are_a_warning() -> None:
    dataset = [*cases(14), case(16)]

    issues = validate_cases(dataset)

    assert errors(issues) == []
    assert warnings(issues) == ["ids should run from 1 to 15 in order, without gaps"]


def test_ids_out_of_order_are_a_warning() -> None:
    dataset = cases(15)
    dataset[0], dataset[1] = dataset[1], dataset[0]

    assert warnings(validate_cases(dataset)) == [
        "ids should run from 1 to 15 in order, without gaps"
    ]


def test_an_empty_field_is_an_error_that_names_the_case_and_the_column() -> None:
    dataset = cases(15)
    dataset[2] = case(3, entrada="", respuesta_esperada="   ")

    assert errors(validate_cases(dataset)) == [
        "case 3: entrada is empty",
        "case 3: respuesta_esperada is empty",
    ]


def test_an_empty_criterion_is_reported_once_as_empty_and_not_as_vague() -> None:
    dataset = cases(15)
    dataset[0] = case(1, criterio="")

    issues = validate_cases(dataset)

    assert errors(issues) == ["case 1: criterio is empty"]
    assert warnings(issues) == []


def test_different_phenomena_are_an_error() -> None:
    dataset = cases(15)
    dataset[4] = case(5, fenomeno="ironía")

    assert errors(validate_cases(dataset)) == [
        "fenomeno must be the same in every row; found 2 values: 'condicional de rumor', 'ironía'"
    ]


def test_a_short_criterion_is_a_warning() -> None:
    dataset = cases(15)
    dataset[8] = case(9, criterio="La respuesta es buena.")

    issues = validate_cases(dataset)

    assert errors(issues) == []
    assert warnings(issues) == [
        "case 9: criterio is 22 characters long (under 40) and may be too vague to grade with"
    ]


def test_a_criterion_of_exactly_forty_characters_is_accepted() -> None:
    dataset = cases(15)
    dataset[0] = case(1, criterio="x" * 40)

    assert validate_cases(dataset) == []


def test_dataset_issues_come_before_case_issues() -> None:
    dataset = cases(3)
    dataset[1] = case(2, entrada="")

    assert [issue.message for issue in validate_cases(dataset)] == [
        "the assignment asks for 15 to 20 cases; found 3",
        "case 2: entrada is empty",
    ]
