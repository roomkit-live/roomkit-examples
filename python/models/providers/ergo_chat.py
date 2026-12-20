"""Stream an Amazon Ergo 1.0 answer through Bedrock or Vercel AI Gateway.

Run from roomkit-examples/python with AWS_BEARER_TOKEN_BEDROCK set.
    uv run --locked --extra providers python -m models.providers.ergo_chat "What is a solar eclipse?"

Use --vercel with AI_GATEWAY_API_KEY to send the prompt through Vercel.
Both routes make a paid request. The answer appears as it arrives.
"""

from __future__ import annotations

import argparse
import asyncio

from roomkit.providers.ai import AIContext, AIMessage
from roomkit_providers.llm.bedrock import Bedrock, BedrockConfig
from roomkit_providers.llm.vercel import Vercel, VercelConfig

from shared.env import require_env


def provider_for(*, vercel: bool, region: str) -> Bedrock | Vercel:
    if vercel:
        key = require_env("AI_GATEWAY_API_KEY")["AI_GATEWAY_API_KEY"]
        return Vercel(
            VercelConfig(
                api_key=key, model="amazon/ergo-1.0", only=["bedrock"], reasoning_effort="low"
            )
        )

    key = require_env("AWS_BEARER_TOKEN_BEDROCK")["AWS_BEARER_TOKEN_BEDROCK"]
    # The endpoint is regional. The US inference profile can route within the US.
    return Bedrock(
        BedrockConfig(
            api_key=key, region=region, model="us.amazon.ergo-1.0", reasoning_effort="low"
        )
    )


async def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("prompt")
    route = parser.add_mutually_exclusive_group()
    route.add_argument("--region", default="us-east-2", help="Bedrock endpoint (default us-east-2)")
    route.add_argument("--vercel", action="store_true", help="Use Vercel AI Gateway")
    args = parser.parse_args()

    context = AIContext(messages=[AIMessage(role="user", content=args.prompt)])
    provider = provider_for(vercel=args.vercel, region=args.region)
    try:
        async for text in provider.generate_stream(context):
            print(text, end="", flush=True)
        print()
    finally:
        await provider.close()


if __name__ == "__main__":
    asyncio.run(main())
