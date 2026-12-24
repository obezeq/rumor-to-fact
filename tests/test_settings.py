from pathlib import Path

import pytest

from rumor_to_fact import settings as settings_module
from rumor_to_fact.domain import ModelKind, RunParams
from rumor_to_fact.settings import CaseGroup, ConfigError, load_config, load_settings, repo_root

VALID_CONFIG = """
system_prompt_file = "config/prompts/system.txt"

[params]
temperature = 0.0
max_tokens = 700
seed = 7
repetitions = 1

[[models]]
id = "vendor/large"
label = "Large"
kind = "large_commercial"
vendor = "Vendor"
region = "USA"

[[models]]
id = "other/small"
label = "Small"
kind = "small"
vendor = "Other"
region = "Europe"

[judge]
model = "third/judge"
"""


@pytest.fixture
def fake_root(tmp_path: Path, monkeypatch: pytest.MonkeyPatch) -> Path:
    """Point the settings module at an empty repository root with a clean environment."""
    monkeypatch.setattr(settings_module, "repo_root", lambda: tmp_path)
    for name in ("OPENROUTER_API_KEY", "OPENROUTER_BASE_URL", "HTTP_REFERER", "APP_TITLE"):
        monkeypatch.delenv(name, raising=False)
    return tmp_path


def write_config(root: Path, text: str = VALID_CONFIG) -> Path:
    path = root / "config" / "evaluation.toml"
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(text, encoding="utf-8")
    return path


def test_repo_root_is_the_directory_that_holds_pyproject() -> None:
    assert (repo_root() / "pyproject.toml").is_file()
    assert (repo_root() / "src" / "rumor_to_fact").is_dir()


def test_load_settings_reads_the_key_from_the_dotenv_file_at_the_repo_root(
    fake_root: Path,
) -> None:
    (fake_root / ".env").write_text("OPENROUTER_API_KEY=test-key-123\n", encoding="utf-8")

    settings = load_settings()

    assert settings.openrouter_api_key is not None
    assert settings.openrouter_api_key.get_secret_value() == "test-key-123"


def test_the_key_never_shows_up_when_settings_are_printed(fake_root: Path) -> None:
    (fake_root / ".env").write_text("OPENROUTER_API_KEY=test-key-123\n", encoding="utf-8")

    settings = load_settings()

    assert "test-key-123" not in repr(settings)
    assert "test-key-123" not in str(settings.model_dump())


def test_load_settings_works_without_a_dotenv_file(fake_root: Path) -> None:
    settings = load_settings()

    assert settings.openrouter_api_key is None
    assert settings.openrouter_base_url == "https://openrouter.ai/api/v1"
    assert settings.http_referer is None
    assert settings.app_title is None


def test_a_blank_key_counts_as_missing(fake_root: Path) -> None:
    (fake_root / ".env").write_text("OPENROUTER_API_KEY=\n", encoding="utf-8")

    assert load_settings().openrouter_api_key is None


def test_environment_variables_override_the_dotenv_file(
    fake_root: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    (fake_root / ".env").write_text("OPENROUTER_API_KEY=from-file\n", encoding="utf-8")
    monkeypatch.setenv("OPENROUTER_API_KEY", "from-env")

    settings = load_settings()

    assert settings.openrouter_api_key is not None
    assert settings.openrouter_api_key.get_secret_value() == "from-env"


def test_unrelated_dotenv_entries_are_ignored(fake_root: Path) -> None:
    (fake_root / ".env").write_text("SOMETHING_ELSE=1\n", encoding="utf-8")

    assert load_settings().openrouter_api_key is None


def test_load_config_parses_models_params_and_judge(fake_root: Path) -> None:
    config = load_config(write_config(fake_root))

    assert config.params == RunParams(temperature=0.0, max_tokens=700, seed=7, repetitions=1)
    assert [model.id for model in config.models] == ["vendor/large", "other/small"]
    assert config.models[0].kind is ModelKind.LARGE_COMMERCIAL
    assert config.judge.model == "third/judge"
    assert config.judge.prompt_version == "v2"
    assert config.judge.temperature == 0.0
    assert config.judge.max_tokens == 500


def test_load_config_resolves_relative_paths_against_the_repo_root(fake_root: Path) -> None:
    write_config(fake_root)

    config = load_config()

    assert config.system_prompt_file == fake_root / "config" / "prompts" / "system.txt"


def test_load_config_keeps_an_absolute_system_prompt_path(fake_root: Path) -> None:
    prompt = fake_root / "elsewhere" / "prompt.txt"
    text = VALID_CONFIG.replace("config/prompts/system.txt", prompt.as_posix())

    config = load_config(write_config(fake_root, text))

    assert config.system_prompt_file == prompt


def test_load_config_reports_a_missing_file(fake_root: Path) -> None:
    with pytest.raises(ConfigError, match="not found"):
        load_config(fake_root / "missing.toml")


def test_load_config_reports_invalid_toml(fake_root: Path) -> None:
    with pytest.raises(ConfigError, match="not valid TOML"):
        load_config(write_config(fake_root, "models = ["))


def test_load_config_reports_an_unknown_model_kind(fake_root: Path) -> None:
    text = VALID_CONFIG.replace('kind = "small"', 'kind = "tiny"')

    with pytest.raises(ConfigError, match="kind"):
        load_config(write_config(fake_root, text))


def test_load_config_rejects_a_model_listed_twice(fake_root: Path) -> None:
    text = VALID_CONFIG.replace('id = "other/small"', 'id = "vendor/large"')

    with pytest.raises(ConfigError, match="more than once"):
        load_config(write_config(fake_root, text))


def test_load_config_rejects_a_config_without_models(fake_root: Path) -> None:
    text = """
system_prompt_file = "config/prompts/system.txt"
models = []

[params]

[judge]
model = "third/judge"
"""

    with pytest.raises(ConfigError, match="models"):
        load_config(write_config(fake_root, text))


def test_a_relative_config_path_is_read_from_the_current_directory(
    fake_root: Path, tmp_path: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    elsewhere = tmp_path / "elsewhere"
    elsewhere.mkdir()
    text = (repo_config := write_config(fake_root)).read_text(encoding="utf-8")
    (elsewhere / "mine.toml").write_text(text.replace("temperature = 0.0", "temperature = 0.5"))
    monkeypatch.chdir(elsewhere)

    assert repo_config.is_file()
    assert load_config(Path("mine.toml")).params.temperature == 0.5


CASE_GROUPS = """
[[case_groups]]
name = "First"
cases = [1, 2]

[[case_groups]]
name = "Last"
cases = [3]
control = true
"""


def test_load_config_reads_the_case_groups_in_order(fake_root: Path) -> None:
    config = load_config(write_config(fake_root, VALID_CONFIG + CASE_GROUPS))

    assert config.case_groups == [
        CaseGroup(name="First", cases=[1, 2]),
        CaseGroup(name="Last", cases=[3], control=True),
    ]


def test_the_case_groups_are_optional(fake_root: Path) -> None:
    assert load_config(write_config(fake_root)).case_groups == []


@pytest.mark.parametrize(
    ("old", "new", "message"),
    [
        pytest.param("cases = [3]", "cases = [2]", "case 2 is listed more than once", id="two"),
        pytest.param("cases = [3]", "cases = [3, 3]", "case 3 is listed more than once", id="one"),
        pytest.param('"Last"', '"First"', "case group 'First' is declared more than", id="name"),
        pytest.param("cases = [3]", "cases = []", "case_groups.1.cases", id="no cases"),
        pytest.param('"Last"', '""', "case_groups.1.name", id="no name"),
    ],
)
def test_load_config_rejects_malformed_case_groups(
    fake_root: Path, old: str, new: str, message: str
) -> None:
    text = VALID_CONFIG + CASE_GROUPS.replace(old, new)

    with pytest.raises(ConfigError, match=message):
        load_config(write_config(fake_root, text))
