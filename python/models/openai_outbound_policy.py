"""An outbound policy on an OpenAI-compatible provider, through ``transport=``.

A host that lets its users name an OpenAI-compatible endpoint (a self-hosted
model, a gateway) must not let that URL reach its own network: a cloud
metadata address, a loopback service. The policy belongs where the address is
dialled, so it judges every request, redirects included.

The native OpenAI chat client and the SDK's image client both accept an
httpx2 transport. PublicOnly rejects a private destination before sending
the request. The native client reports a refusal without leaking the
underlying exception. The image client reports a failed attempt.

Runs without a key: a MockTransport stands in for the endpoint.

Run with:
    uv run --locked --extra openai python -m models.openai_outbound_policy
"""

from __future__ import annotations

import asyncio

import httpx2
from roomkit.providers import validate_public_url
from roomkit.providers.ai import AIContext, AIMessage, ProviderError
from roomkit.providers.image import ImageGenerationError
from roomkit.providers.openai import OpenAIImageConfig, OpenAIImageProvider
from roomkit_providers.llm.openai import OpenAI, OpenAIConfig

from shared import setup_logging

logger = setup_logging("openai_outbound_policy")

COMPLETION = {
    "id": "c1",
    "object": "chat.completion",
    "created": 0,
    "model": "local-model",
    "choices": [
        {"index": 0, "message": {"role": "assistant", "content": "Hi!"}, "finish_reason": "stop"}
    ],
    "usage": {"prompt_tokens": 3, "completion_tokens": 2, "total_tokens": 5},
}

# A 1x1 PNG, as an images endpoint returns it.
IMAGES = {
    "created": 0,
    "data": [
        {
            "b64_json": "iVBORw0KGgoAAAANSUhEUgAAAAEAAAABCAYAAAAfFcSJAAAADUlEQVR42mNk"
            "YPhfDwAChwGA60e6kgAAAABJRU5ErkJggg=="
        }
    ],
}


class PublicOnly(httpx2.AsyncBaseTransport):
    """Refuses a request to a private or reserved address, then hands it on.

    The demo skips DNS (``resolve_dns=False``) to run offline; a production
    policy resolves the name and connects to the address it judged. The
    refusal is raised as ``httpx2.ConnectError``, which the providers read as
    a request that never left: an image attempt is reported ``failed``, not
    ``unknown`` (possibly billed).
    """

    def __init__(self, inner: httpx2.AsyncBaseTransport) -> None:
        self._inner = inner

    async def handle_async_request(self, request: httpx2.Request) -> httpx2.Response:
        try:
            validate_public_url(str(request.url), resolve_dns=False)
        except ValueError as refusal:
            raise httpx2.ConnectError(str(refusal), request=request) from refusal
        return await self._inner.handle_async_request(request)

    async def aclose(self) -> None:
        await self._inner.aclose()


def root_cause(exc: BaseException) -> BaseException:
    """The policy's refusal, under the SDK's connection error that carries it."""
    while exc.__cause__ is not None:
        exc = exc.__cause__
    return exc


async def ask(base_url: str) -> None:
    endpoint = httpx2.MockTransport(lambda request: httpx2.Response(200, json=COMPLETION))
    config = OpenAIConfig(api_key="user-key", model="local-model", base_url=base_url)
    provider = OpenAI(config, transport=PublicOnly(endpoint))
    try:
        reply = await provider.generate(AIContext(messages=[AIMessage(role="user", content="Hi")]))
        logger.info("%s answered: %s", base_url, reply.content)
    except ProviderError as exc:
        logger.info("%s refused: %s", base_url, exc)
    finally:
        await provider.close()


async def draw(base_url: str) -> None:
    endpoint = httpx2.MockTransport(lambda request: httpx2.Response(200, json=IMAGES))
    config = OpenAIImageConfig(api_key="user-key", model="gpt-image-2", base_url=base_url)
    images = OpenAIImageProvider(config, transport=PublicOnly(endpoint))
    try:
        [image] = await images.generate("an origami fox")
        logger.info("%s drew a %s", base_url, image.mime_type)
    except ImageGenerationError as exc:
        [attempt] = exc.attempts  # "failed": nothing left, nothing was billed
        logger.info("%s refused, %s: %s", base_url, attempt.status, root_cause(exc))
    finally:
        await images.close()


async def main() -> None:
    await ask("https://models.example.com/v1")
    await ask("http://169.254.169.254/v1")  # a cloud metadata address
    await draw("https://images.example.com/v1")
    await draw("http://169.254.169.254/v1")


if __name__ == "__main__":
    asyncio.run(main())
