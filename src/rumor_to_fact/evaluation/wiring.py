"""Composition helpers shared by ``evaluar.py``, ``rtf run`` and ``rtf judge``."""

from collections.abc import Callable, Sequence

from rumor_to_fact.domain import DRY_RUN_PREFIX
from rumor_to_fact.llm.base import ChatClient, ChatRequest, ChatResult
from rumor_to_fact.llm.cache import CachedChatClient
from rumor_to_fact.llm.fake import FakeChatClient
from rumor_to_fact.llm.openrouter import OpenRouterClient
from rumor_to_fact.settings import EvaluationConfig, Settings


class ModelSelectionError(ValueError):
    """A requested model id is not one of the configured models."""


def select_models(config: EvaluationConfig, wanted: Sequence[str] | None) -> EvaluationConfig:
    """Return ``config`` restricted to the model ids in ``wanted``, in config order.

    No selection (``None`` or empty) keeps every configured model.

    Raises:
        ModelSelectionError: If an id in ``wanted`` is not a configured model.
    """
    if not wanted:
        return config
    known = [model.id for model in config.models]
    unknown = [model_id for model_id in wanted if model_id not in known]
    if unknown:
        raise ModelSelectionError(
            f"unknown model(s): {', '.join(unknown)}; the config lists: {', '.join(known)}"
        )
    selected = [model for model in config.models if model.id in wanted]
    return config.model_copy(update={"models": selected})


def build_client(
    settings: Settings,
    *,
    dry_run: bool,
    use_cache: bool,
    accept: Callable[[ChatResult], bool] | None = None,
) -> ChatClient:
    """Return the chat client for a run.

    A dry run gets an offline client that returns a labelled placeholder; it needs no API
    key and is never cached, so a placeholder can not be mistaken for a model answer
    later. A real run gets the OpenRouter client, behind the disk cache unless
    ``use_cache`` is false.

    Args:
        settings: Source of the API key and the endpoint.
        dry_run: Return placeholders instead of calling the API.
        use_cache: Answer repeated requests from the disk cache.
        accept: Tells the cache whether a result is worth storing; see
            ``CachedChatClient``.

    Raises:
        LLMError: If a real run is requested and no API key is configured.
    """
    if dry_run:
        return FakeChatClient(_dry_run_reply)
    client = OpenRouterClient(settings)
    return CachedChatClient(client, accept=accept) if use_cache else client


def _dry_run_reply(request: ChatRequest) -> str:
    """Return the placeholder, which names no model so the blind session stays blind."""
    return f"{DRY_RUN_PREFIX} No request was sent to the model."
