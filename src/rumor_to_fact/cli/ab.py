"""The ``rtf ab-judge`` command: compare judge prompt versions against the author grades."""

from pathlib import Path
from typing import Annotated

import typer

from rumor_to_fact.analysis.ab import (
    VariantDifference,
    VariantScore,
    compare_judge_variants,
    no_winner_reason,
    pick_winner,
    variant_differences,
)
from rumor_to_fact.cli._project import ResultsOption, fail, load_results
from rumor_to_fact.domain import Grade
from rumor_to_fact.reporting.tables import decimal, markdown_table, percent

NOT_GRADED = "not graded"


def register(app: typer.Typer) -> None:
    """Attach the ``ab-judge`` command to the app."""
    app.command("ab-judge")(ab_judge)


def ab_judge(
    variant: Annotated[
        list[str],
        typer.Option(
            "--variant",
            help="A results file judged with one prompt version, as NAME=PATH. Repeatable.",
        ),
    ],
    results: ResultsOption = None,
) -> None:
    """Compare judge prompt versions: agreement and kappa of each against the author grades."""
    human_rows = load_results(results)
    variant_rows = {
        name: load_results(_existing(name, path)) for name, path in _parse_variants(variant).items()
    }
    scores = compare_judge_variants(human_rows, variant_rows)
    if not any(score.n for score in scores):
        typer.echo("No results yet: no answer has both an author grade and a variant's grade.")
        return
    typer.echo(_scores_table(scores))
    winner = pick_winner(scores)
    typer.echo(
        f"\nWinner: {winner.name} (closest to the author grades on the answers every "
        "variant graded)."
        if winner
        else f"\nNo winner: {no_winner_reason(scores)}."
    )
    differences = variant_differences(human_rows, variant_rows)
    typer.echo(f"\nAnswers the variants graded differently: {len(differences)}")
    if differences:
        typer.echo(f"\n{_differences_table(differences, list(variant_rows))}")


def _parse_variants(values: list[str]) -> dict[str, Path]:
    variants: dict[str, Path] = {}
    for value in values:
        name, separator, location = value.partition("=")
        if not (name and separator and location):
            raise typer.BadParameter(f"expected NAME=PATH, got {value!r}", param_hint="--variant")
        if name in variants:
            raise typer.BadParameter(f"the variant {name!r} is given twice", param_hint="--variant")
        variants[name] = Path(location)
    return variants


def _existing(name: str, path: Path) -> Path:
    """Return the path, failing when it is missing: a missing variant file is a typo."""
    if not path.is_file():
        fail(f"variant {name}: {path} not found")
    return path


def _scores_table(scores: list[VariantScore]) -> str:
    return markdown_table(
        ["Variant", "Coverage", "Compared", "Agreement", "Kappa"],
        [
            [
                score.name,
                percent(score.coverage),
                score.n,
                percent(score.raw_agreement),
                decimal(score.kappa),
            ]
            for score in scores
        ],
    )


def _differences_table(differences: list[VariantDifference], names: list[str]) -> str:
    return markdown_table(
        ["Case", "Model", "Author", *names],
        [
            [
                item.case_id,
                item.model,
                _label(item.human),
                *(_label(item.grades[name]) for name in names),
            ]
            for item in differences
        ],
    )


def _label(grade: Grade | None) -> str:
    return NOT_GRADED if grade is None else grade.value
