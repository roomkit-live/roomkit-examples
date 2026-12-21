"""Typed image options and observable outcomes; mock by default, no key required.

The mock draws without progress events, so only the paid providers log each
attempt as it lands (``on_progress``).

Run: uv run --locked --extra openai python -m media.images.image_generation_options
Paid: uv run --extra openai python -m media.images.image_generation_options --provider openai
Paid: uv run --extra gemini python -m media.images.image_generation_options --provider gemini

Environment variables:
    OPENAI_API_KEY — for --provider openai
    GEMINI_API_KEY — for --provider gemini
"""

from __future__ import annotations

import argparse
import asyncio
import logging

from roomkit import (
    ImageAttempt,
    ImageGenerationError,
    ImageOptions,
    ImageProvider,
    MockImageProvider,
)

from shared import require_env

logger = logging.getLogger("roomkit.examples.images")


async def report(attempt: ImageAttempt) -> None:
    logger.info("%s %s usage=%s", attempt.id, attempt.status, attempt.usage)


def build_provider(name: str) -> ImageProvider:
    if name == "openai":
        from roomkit_providers.image.openai import OpenAIImage, OpenAIImageConfig

        return OpenAIImage(
            OpenAIImageConfig(
                api_key=require_env("OPENAI_API_KEY")["OPENAI_API_KEY"],
                model="gpt-image-2.5-flare",
            )
        )
    if name == "gemini":
        from roomkit_providers.image.gemini import GeminiImage, GeminiImageConfig

        return GeminiImage(
            GeminiImageConfig(
                api_key=require_env("GEMINI_API_KEY")["GEMINI_API_KEY"],
                model="gemini-nano-banana-2.1",
            )
        )
    return MockImageProvider()


async def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--provider", choices=["mock", "openai", "gemini"], default="mock")
    args = parser.parse_args()
    options = {
        "mock": ImageOptions(),
        "openai": ImageOptions(quality="high", output_format="webp", partial_images=1),
        "gemini": ImageOptions(aspect_ratio="16:9", image_size="1K"),
    }
    provider = build_provider(args.provider)
    try:
        try:
            results = await provider.generate_with_options(
                "An origami fox on a white background",
                options=options[args.provider],
                # MockImageProvider rejects a progress callback: it has no events.
                on_progress=report if args.provider != "mock" else None,
            )
        except ImageGenerationError as error:
            logger.error("%s; available outcomes=%s", error, len(error.attempts))
            results = error.results
        for result in results:
            logger.info("Received %s (%s bytes)", result.mime_type, len(result.decoded()))
    finally:
        await provider.close()


if __name__ == "__main__":
    logging.basicConfig(level=logging.INFO)
    asyncio.run(main())
