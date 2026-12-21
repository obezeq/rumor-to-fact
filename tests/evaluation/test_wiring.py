from pathlib import Path

import pytest
from pydantic import SecretStr

from rumor_to_fact.domain import DRY_RUN_PREFIX, ModelKind, ModelSpec, RunParams
from rumor_to_fact.evaluation.wiring import (
    ModelSelectionError,
    build_client,
    select_models,
)
from rumor_to_fact.llm.base import ChatMessage, ChatRequest, LLMError
from rumor_to_fact.llm.cache import CachedChatClient
from rumor_to_fact.llm.fake import FakeChatClient
from rumor_to_fact.llm.openrouter import OpenRouterClient
from rumor_to_fact.settings import EvaluationConfig, JudgeConfig, Settings


def model(model_id: str) -> ModelSpec:
    return ModelSpec(id=model_id, label=model_id, kind=ModelKind.SMALL, vendor="V", region="R")


CONFIG = EvaluationConfig(
    system_prompt_file=Path("unused.txt"),
    params=RunParams(),
    models=[model("a/one"), model("b/two"), model("c/three")],
    judge=JudgeConfig(model="third/judge"),
)
WITH_KEY = Settings(_env_file=None, openrouter_api_key=SecretStr("fake-key-for-tests-only"))
WITHOUT_KEY = Settings(_env_file=None, openrouter_api_key=None)
REQUEST = ChatRequest(
    model="a/one",
    messages=(ChatMessage(role="user", content="¿Qué color es éste?"),),
    temperature=0.0,
    max_tokens=700,
)


@pytest.mark.parametrize("wanted", [None, []])
def test_no_selection_keeps_every_model(wanted: list[str] | None) -> None:
    assert select_models(CONFIG, wanted) == CONFIG


def test_a_selection_keeps_the_config_order_and_everything_else() -> None:
    selected = select_models(CONFIG, ["c/three", "a/one"])

    assert [spec.id for spec in selected.models] == ["a/one", "c/three"]
    assert selected.params == CONFIG.params
    assert selected.judge == CONFIG.judge


def test_an_unknown_model_is_rejected_with_the_known_ids() -> None:
    with pytest.raises(ModelSelectionError, match=r"x/unknown.*a/one, b/two, c/three"):
        select_models(CONFIG, ["a/one", "x/unknown"])


def test_a_dry_run_needs_no_key_and_never_caches() -> None:
    client = build_client(WITHOUT_KEY, dry_run=True, use_cache=True)

    assert isinstance(client, FakeChatClient)


def test_a_dry_run_answer_is_labelled_and_repeatable() -> None:
    client = build_client(WITHOUT_KEY, dry_run=True, use_cache=False)

    first, second = client.complete(REQUEST), client.complete(REQUEST)

    assert first.text.startswith(DRY_RUN_PREFIX)
    assert first.text == second.text


def test_a_dry_run_answer_does_not_name_the_model() -> None:
    client = build_client(WITHOUT_KEY, dry_run=True, use_cache=False)

    assert "a/one" not in client.complete(REQUEST).text


def test_a_real_run_caches_the_openrouter_client_by_default() -> None:
    assert isinstance(build_client(WITH_KEY, dry_run=False, use_cache=True), CachedChatClient)


def test_a_real_run_can_skip_the_cache() -> None:
    assert isinstance(build_client(WITH_KEY, dry_run=False, use_cache=False), OpenRouterClient)


def test_a_real_run_without_a_key_fails_with_a_clear_message() -> None:
    with pytest.raises(LLMError, match="OPENROUTER_API_KEY"):
        build_client(WITHOUT_KEY, dry_run=False, use_cache=True)
