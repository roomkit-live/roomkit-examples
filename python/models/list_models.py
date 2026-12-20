"""Compare the model catalogs shipped with roomkit-providers.

Run from the Python examples directory with:
    uv run --locked --extra providers python -m models.list_models

With OPENAI_API_KEY and OPENROUTER_API_KEY unset, this example makes no
network requests. It reads model metadata and prices from available_models()
and estimates the cost of a sample turn using ModelPricing.cost_for().

Set either key to also call list_models() for that account. Live availability
can differ from the installed catalog, which reflects the package version.
"""

from __future__ import annotations

import asyncio
import os

from roomkit.providers.ai import ModelInfo, ModelPricing
from roomkit_providers.llm.anthropic import Anthropic
from roomkit_providers.llm.cerebras import Cerebras
from roomkit_providers.llm.deepseek import DeepSeek
from roomkit_providers.llm.gemini import Gemini
from roomkit_providers.llm.kimi import Kimi
from roomkit_providers.llm.meta import Meta
from roomkit_providers.llm.minimax import MiniMax
from roomkit_providers.llm.mistral import Mistral
from roomkit_providers.llm.ollama import Ollama
from roomkit_providers.llm.openai import OpenAI, OpenAIConfig
from roomkit_providers.llm.openrouter import OpenRouter, OpenRouterConfig
from roomkit_providers.llm.polargrid import PolarGrid
from roomkit_providers.llm.qwen import Qwen
from roomkit_providers.llm.xai import XAI

CURATED_PROVIDERS = {
    "Cerebras": Cerebras,
    "Anthropic": Anthropic,
    "OpenAI": OpenAI,
    "OpenRouter": OpenRouter,
    "Gemini": Gemini,
    "Mistral": Mistral,
    "xAI": XAI,
    "DeepSeek": DeepSeek,
    "MiniMax": MiniMax,
    "Kimi": Kimi,
    "Qwen": Qwen,
    "Meta": Meta,
    "Ollama": Ollama,
    "PolarGrid": PolarGrid,
}


def _format(model: ModelInfo) -> str:
    ctx = f"{model.context_window:,}" if model.context_window else "?"
    vision = "👁 " if model.supports_vision else "   "
    flag = " (deprecated)" if model.deprecated else ""
    return f"  {vision}{model.id:<32} ctx={ctx:<12}{_format_price(model.pricing):<26}{flag}"


def _format_price(pricing: ModelPricing | None) -> str:
    """One model's rates, or why there are none.

    Ollama serves weights pulled onto your own hardware and PolarGrid runs on
    private edges: neither publishes a per-token price, so those catalogs say
    so rather than claiming zero.
    """
    if pricing is None:
        return "no published rate"
    rates = f"${pricing.input_per_million:g}/${pricing.output_per_million:g} per M"
    if pricing.cache_read_per_million is not None:
        rates += f" (cached in ${pricing.cache_read_per_million:g})"
    return rates


def show_curated_catalogs() -> None:
    """Print the offline catalog for every provider — no key required."""
    for label, provider_cls in CURATED_PROVIDERS.items():
        models = provider_cls.available_models()
        print(f"\n{label} — {len(models)} curated models")
        for model in models:
            print(_format(model))


def show_what_a_turn_costs() -> None:
    """Price cached input separately from fresh input at the installed rates."""
    usage = {
        "input_tokens": 12_693,
        "output_tokens": 20,
        "cache_read_input_tokens": 48_000,
    }
    print(f"\nWhat one turn costs — usage {usage}")
    for provider_cls, model_id in (
        (Gemini, "gemini-3.8-flash"),
        (Anthropic, "claude-opus-5"),
        (OpenAI, "gpt-6.2-sol"),
    ):
        entry = next((m for m in provider_cls.available_models() if m.id == model_id), None)
        if entry is None or entry.pricing is None:
            print(f"  {model_id:<32} no published rate in this catalog")
            continue
        cost = entry.pricing.cost_for(usage)
        print(
            f"  {model_id:<32} ${cost:.6f} {entry.pricing.currency}"
            f"   (rates verified {entry.pricing.verified})"
        )


async def show_live_openai() -> None:
    """Query OpenAI's live /v1/models when an API key is available."""
    api_key = os.environ.get("OPENAI_API_KEY")
    if not api_key:
        print("\n(set OPENAI_API_KEY to see a live list_models() call)")
        return

    provider = OpenAI(OpenAIConfig(api_key=api_key, model="gpt-6.2-sol"))
    try:
        live = await provider.list_models()
        print(f"\nOpenAI live — {len(live)} models reported by the API")
        for model in live:
            print(_format(model))
    finally:
        await provider.close()


async def show_live_openrouter() -> None:
    """Query OpenRouter's live /models — its full catalog, with metadata."""
    api_key = os.environ.get("OPENROUTER_API_KEY")
    if not api_key:
        print("\n(set OPENROUTER_API_KEY to list every model OpenRouter exposes)")
        return

    provider = OpenRouter(OpenRouterConfig(api_key=api_key, model="openai/gpt-5.6-sol"))
    try:
        live = await provider.list_models()
        print(f"\nOpenRouter live — {len(live)} models reported by the API")
        for model in live:
            print(_format(model))
    finally:
        await provider.close()


async def main() -> None:
    show_curated_catalogs()
    show_what_a_turn_costs()
    await show_live_openai()
    await show_live_openrouter()


if __name__ == "__main__":
    asyncio.run(main())
