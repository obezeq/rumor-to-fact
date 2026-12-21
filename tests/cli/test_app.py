import sys
from collections.abc import Iterator
from importlib.metadata import version
from pathlib import Path

import pytest
import typer
from typer.testing import CliRunner

import rumor_to_fact.cli as cli_package
from rumor_to_fact.cli.app import COMMAND_MODULES, app, register_commands

runner = CliRunner()


@pytest.fixture
def plugin_dir(tmp_path: Path, monkeypatch: pytest.MonkeyPatch) -> Iterator[Path]:
    """A directory whose modules are importable as ``rumor_to_fact.cli.<name>``."""
    monkeypatch.setattr(cli_package, "__path__", [*cli_package.__path__, str(tmp_path)])
    before = set(sys.modules)
    yield tmp_path
    for name in set(sys.modules) - before:
        del sys.modules[name]


def empty_app() -> typer.Typer:
    fresh = typer.Typer()

    @fresh.callback()
    def main() -> None:
        """Test app."""

    return fresh


def test_version_prints_the_package_version() -> None:
    result = runner.invoke(app, ["version"])

    assert result.exit_code == 0
    assert result.output.strip() == f"rumor-to-fact {version('rumor-to-fact')}"


def test_help_lists_the_version_command() -> None:
    result = runner.invoke(app, ["--help"])

    assert result.exit_code == 0
    assert "version" in result.output


def test_running_without_arguments_shows_the_help() -> None:
    result = runner.invoke(app, [])

    assert "Usage" in result.output
    assert "version" in result.output


def test_the_app_looks_for_one_module_per_command_group() -> None:
    assert COMMAND_MODULES == ("run", "judge", "grade", "report", "validate", "ab", "status")


def test_registers_the_commands_of_a_module_that_exists(plugin_dir: Path) -> None:
    (plugin_dir / "hello_plugin.py").write_text(
        "import typer\n\n\n"
        "def register(app: typer.Typer) -> None:\n"
        "    @app.command()\n"
        "    def hello() -> None:\n"
        "        typer.echo('hello from the plugin')\n",
        encoding="utf-8",
    )
    target = empty_app()

    register_commands(target, ["hello_plugin"])

    result = runner.invoke(target, ["hello"])
    assert result.exit_code == 0
    assert result.output.strip() == "hello from the plugin"


def test_a_command_module_that_does_not_exist_is_an_error(plugin_dir: Path) -> None:
    with pytest.raises(ModuleNotFoundError, match="deleted_command"):
        register_commands(empty_app(), ["deleted_command"])


def test_every_listed_command_module_is_registered() -> None:
    result = runner.invoke(app, ["--help"])

    for command in (
        "run",
        "judge",
        "grade",
        "report",
        "evidence",
        "validate",
        "ab-judge",
        "status",
    ):
        assert command in result.output


def test_does_not_hide_a_missing_dependency_of_an_existing_module(plugin_dir: Path) -> None:
    (plugin_dir / "broken_plugin.py").write_text(
        "import a_dependency_that_is_not_installed\n", encoding="utf-8"
    )

    with pytest.raises(ModuleNotFoundError, match="a_dependency_that_is_not_installed"):
        register_commands(empty_app(), ["broken_plugin"])


def test_does_not_hide_a_module_without_a_register_function(plugin_dir: Path) -> None:
    (plugin_dir / "incomplete_plugin.py").write_text("VALUE = 1\n", encoding="utf-8")

    with pytest.raises(AttributeError, match="register"):
        register_commands(empty_app(), ["incomplete_plugin"])
