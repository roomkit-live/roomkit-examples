"""Decision models shared by the examples. Mock runs need only RoomKit."""

from __future__ import annotations

import logging
import os

from roomkit import Classifier, LLMClassifier

from shared import require_env
from shared.chat import ChatClients, check_google_route

logger = logging.getLogger(__name__)


async def start_local_classifier() -> Classifier:
    """Load the managed model before timing decisions or starting a conversation."""
    from roomkit_providers.classifiers.llamacpp import LlamaCppClassifier
    from roomkit_providers.llm.llamacpp import LlamaCppConfig

    model = os.environ.get("LLAMACPP_MODEL", "LiquidAI/d1-2B-GGUF:Q8_0")
    classifier = LlamaCppClassifier(LlamaCppConfig(model=model))
    logger.info("Starting the local decision model (the first run downloads it)...")
    try:
        await classifier.start()
    except BaseException:
        await classifier.close()
        raise
    return classifier


def jev_classifier() -> Classifier:
    """Use the API key and any TypeSafe endpoint selected by the caller."""
    from roomkit_providers.classifiers.jev import JevClassifier

    return JevClassifier(require_env("TYPESAFE_API_KEY")["TYPESAFE_API_KEY"])


def hosted_classifier(kind: str, clients: ChatClients) -> Classifier | None:
    """Return a hosted classifier, leaving each example's offline script to the caller."""
    if kind == "jev":
        return jev_classifier()
    if kind == "openai":
        from roomkit_providers.classifiers.openai import OpenAIClassifier

        if os.getenv("OPENAI_BASE_URL"):
            raise ValueError("The OpenAI Decisions example cannot use OPENAI_BASE_URL")
        return OpenAIClassifier(require_env("OPENAI_API_KEY")["OPENAI_API_KEY"])
    if kind == "gemini":
        from roomkit_providers.classifiers.gemini import GeminiClassifier

        check_google_route()
        key = require_env("GEMINI_API_KEY")["GEMINI_API_KEY"]
        return GeminiClassifier(key, model="gemini-decision-1")
    if kind == "anthropic":
        from roomkit_providers.llm.anthropic import Anthropic, AnthropicConfig

        key = require_env("ANTHROPIC_API_KEY")["ANTHROPIC_API_KEY"]
        config = AnthropicConfig(
            base_url=os.getenv("ANTHROPIC_BASE_URL") or None, api_key=key, model="claude-haiku-5-5"
        )
        return LLMClassifier(clients.own(Anthropic(config)))
    return None
