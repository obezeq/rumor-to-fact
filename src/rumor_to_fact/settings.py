"""Runtime settings (environment, ``.env``) and the evaluation config (TOML)."""

import tomllib
from pathlib import Path
from typing import Self

from pydantic import BaseModel, Field, SecretStr, ValidationError, field_validator, model_validator
from pydantic_settings import BaseSettings, SettingsConfigDict

from rumor_to_fact.domain import ModelSpec, RunParams

DEFAULT_CONFIG = Path("config/evaluation.toml")


class ConfigError(Exception):
    """The evaluation config file is missing or invalid."""


class Settings(BaseSettings):
    """Secrets and endpoints, read from the environment and from ``.env`` at the repo root.

    The API key is a ``SecretStr`` so it never appears in a repr, a log or a dump.
    ``http_referer`` and ``app_title`` are attribution headers that stay absent unless
    the author opts in.
    """

    model_config = SettingsConfigDict(env_file_encoding="utf-8", extra="ignore")

    openrouter_api_key: SecretStr | None = None
    openrouter_base_url: str = "https://openrouter.ai/api/v1"
    http_referer: str | None = None
    app_title: str | None = None

    @field_validator("openrouter_api_key", mode="before")
    @classmethod
    def _blank_key_is_missing(cls, value: object) -> object:
        if isinstance(value, str) and not value.strip():
            return None
        return value


class JudgeConfig(BaseModel):
    """The judge model and the prompt variant it is asked with."""

    model: str
    prompt_version: str = "v2"
    temperature: float = Field(default=0.0, ge=0.0)
    max_tokens: int = Field(default=500, gt=0)


class CaseGroup(BaseModel, frozen=True):
    """Cases of ``casos.csv`` that set the same task, counted together in the report.

    Attributes:
        name: The heading of the group in the report.
        cases: The ids of its cases.
        control: Whether its cases are controls, which hold no rumour.
    """

    name: str = Field(min_length=1)
    cases: list[int] = Field(min_length=1)
    control: bool = False


class EvaluationConfig(BaseModel):
    """What defines an evaluation: prompt, shared parameters, models, judge, case groups.

    The case groups only shape the report: no request and no manifest carries them.
    """

    system_prompt_file: Path
    params: RunParams
    models: list[ModelSpec] = Field(min_length=1)
    judge: JudgeConfig
    case_groups: list[CaseGroup] = Field(default_factory=list)

    @model_validator(mode="after")
    def _model_ids_are_unique(self) -> Self:
        seen: set[str] = set()
        for model in self.models:
            if model.id in seen:
                raise ValueError(f"model {model.id!r} is listed more than once")
            seen.add(model.id)
        return self

    @model_validator(mode="after")
    def _case_groups_do_not_overlap(self) -> Self:
        names: set[str] = set()
        cases: set[int] = set()
        for group in self.case_groups:
            if group.name in names:
                raise ValueError(f"case group {group.name!r} is declared more than once")
            names.add(group.name)
            for case_id in group.cases:
                if case_id in cases:
                    raise ValueError(f"case {case_id} is listed more than once in case_groups")
                cases.add(case_id)
        return self


def repo_root() -> Path:
    """Return the repository root (the directory that holds ``pyproject.toml``)."""
    return Path(__file__).resolve().parents[2]


def load_settings() -> Settings:
    """Load settings from the environment, falling back to ``.env`` at the repo root."""
    return Settings(_env_file=repo_root() / ".env")


def load_config(path: Path | None = None) -> EvaluationConfig:
    """Load and validate the evaluation config.

    Without a path, the config of the repository (``DEFAULT_CONFIG``) is read, whatever
    the working directory. A path given by the caller is used as it is, so a relative one
    is relative to the working directory, like every other path option. The
    ``system_prompt_file`` named inside the config is relative to the repository root.

    Raises:
        ConfigError: If the file is missing, is not valid TOML or fails validation.
    """
    config_path = repo_root() / DEFAULT_CONFIG if path is None else path
    try:
        with config_path.open("rb") as handle:
            data = tomllib.load(handle)
    except FileNotFoundError as error:
        raise ConfigError(f"config file not found: {config_path}") from error
    except tomllib.TOMLDecodeError as error:
        raise ConfigError(f"{config_path} is not valid TOML: {error}") from error
    try:
        config = EvaluationConfig.model_validate(data)
    except ValidationError as error:
        raise ConfigError(f"{config_path} is invalid:\n{error}") from error
    return config.model_copy(update={"system_prompt_file": _from_root(config.system_prompt_file)})


def _from_root(path: Path) -> Path:
    return path if path.is_absolute() else repo_root() / path
