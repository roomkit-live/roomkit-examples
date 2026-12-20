"""OpenAI AI example — AI-powered assistant using OpenAI GPT.

Run with:
    OPENAI_API_KEY=sk-... uv run --locked --extra providers python -m models.openai_ai
"""

from __future__ import annotations

import asyncio
import os
import sys
from contextlib import AsyncExitStack

from roomkit import (
    AIChannel,
    ChannelCategory,
    InboundMessage,
    RoomEvent,
    RoomKit,
    TextContent,
    WebSocketChannel,
)
from roomkit_providers.llm.openai import OpenAI, OpenAIConfig

from shared import require_env


async def main() -> None:
    # --- Configuration -------------------------------------------------------
    env = require_env("OPENAI_API_KEY")

    config = OpenAIConfig(
        base_url=os.getenv("OPENAI_BASE_URL") or None,
        api_key=env["OPENAI_API_KEY"],
        model="gpt-6.2-sol",
    )
    provider = OpenAI(config)

    # --- RoomKit setup -------------------------------------------------------
    async with AsyncExitStack() as stack:
        stack.push_async_callback(provider.close)
        kit = await stack.enter_async_context(RoomKit())
        ws = WebSocketChannel("ws-user")
        ai = AIChannel(
            "ai-assistant",
            provider=provider,
            system_prompt="You are a helpful assistant. Keep answers concise.",
        )

        kit.register_channel(ws)
        kit.register_channel(ai)

        # Capture what the user receives back.
        inbox: list[RoomEvent] = []

        async def on_receive(_conn: str, event: RoomEvent) -> None:
            inbox.append(event)

        ws.register_connection("user-conn", on_receive, room_id="demo-room")

        await kit.create_room(room_id="demo-room")
        await kit.attach_channel("demo-room", "ws-user")
        await kit.attach_channel("demo-room", "ai-assistant", category=ChannelCategory.INTELLIGENCE)

        # --- Send a message and get an AI response -------------------------------
        result = await kit.process_inbound(
            InboundMessage(
                channel_id="ws-user",
                sender_id="user",
                content=TextContent(body="What is RoomKit?"),
            )
        )
        print(f"Sent message -> blocked={result.blocked}")
        if result.error is not None:
            sys.exit(f"The AI call failed: {result.error}")

        # Show the AI response delivered back to the user.
        for ev in inbox:
            print(f"  AI replied: {ev.content.body}")  # type: ignore[union-attr]

        # --- Show conversation history -------------------------------------------
        events = await kit.store.list_events("demo-room")
        print(f"\nRoom history ({len(events)} events):")
        for ev in events:
            print(f"  [{ev.source.channel_id}] {ev.content.body}")  # type: ignore[union-attr]


if __name__ == "__main__":
    asyncio.run(main())
