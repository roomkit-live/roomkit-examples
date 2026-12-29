"""Client ownership and vendor routing for chat examples."""

from __future__ import annotations

import os
from collections.abc import Awaitable, Callable
from contextlib import AsyncExitStack
from functools import wraps
from typing import Concatenate

from roomkit import RoomKit
from roomkit.providers.ai import AIProvider
from roomkit.video.vision import VisionProvider


def check_google_route(*, vertex: bool = False) -> None:
    """Stop before opening a client if it would bypass the selected Google service."""
    gateway = "GOOGLE_VERTEX_BASE_URL" if vertex else "GOOGLE_GEMINI_BASE_URL"
    if os.getenv(gateway):
        raise ValueError(f"This chat demo cannot use the custom gateway set by {gateway}")
    if vertex:
        return
    mode = "GOOGLE_GENAI_USE_ENTERPRISE"
    if mode not in os.environ:
        mode = "GOOGLE_GENAI_USE_VERTEXAI"
    if os.getenv(mode, "").lower() in {"true", "1"}:
        raise ValueError(f"{mode} selects Vertex. Run models.gemini_vertex_ai instead.")


class ChatClients:
    """Own the chat and vision clients created by one run. A channel may share a client."""

    def __init__(self, stack: AsyncExitStack, kits: AsyncExitStack) -> None:
        self._kits = kits
        self._stack = stack
        self._registered: set[int] = set()

    def close_kit_first(self, kit: RoomKit) -> None:
        """Register shutdown before setup can fail, even before creating a client."""
        self._kits.push_async_callback(kit.close)

    def own[C: AIProvider | VisionProvider](self, client: C) -> C:
        # The bound callback keeps the client alive until the stack unwinds.
        if id(client) not in self._registered:
            self._stack.push_async_callback(client.close)
            self._registered.add(id(client))
        return client


def with_chat_clients[**P, T](
    run: Callable[Concatenate[ChatClients, P], Awaitable[T]],
) -> Callable[P, Awaitable[T]]:
    """Give the example its own cleanup stack, outside the room's lifetime."""

    @wraps(run)
    async def scoped(*args: P.args, **kwargs: P.kwargs) -> T:
        async with AsyncExitStack() as stack, AsyncExitStack() as kits:
            return await run(ChatClients(stack, kits), *args, **kwargs)

    return scoped


async def run_with_client[T](provider: AIProvider | None, work: Awaitable[T]) -> T:
    """Close a CLI-created provider on the same loop as the example."""
    try:
        return await work
    finally:
        if provider is not None:
            await provider.close()
