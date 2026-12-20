"""Route a native Discord message through the example without logging in."""

from __future__ import annotations

from importlib.util import find_spec
from types import SimpleNamespace
from unittest.mock import AsyncMock

import pytest

pytestmark = pytest.mark.skipif(
    find_spec("roomkit_providers") is None, reason="requires --extra providers"
)


async def test_echo_returns_to_the_originating_chat(monkeypatch: pytest.MonkeyPatch) -> None:
    from messaging import discord_bot as demo
    from roomkit import ProviderResult, RoomKit
    from roomkit_providers.discord.bot import (
        DiscordBot,
        DiscordConfig,
        DiscordGateway,
        parse_discord_message,
    )

    kit = RoomKit()
    source = DiscordGateway(DiscordConfig(bot_token="test-only"), channel_id="chat")
    bot = DiscordBot(source)
    sent = AsyncMock(return_value=ProviderResult(success=True))
    monkeypatch.setattr(bot, "send", sent)
    demo.register_echo(kit, "chat", bot)
    try:
        for channel in (101, 202):
            message = SimpleNamespace(
                id=channel + 1,
                content="hello",
                attachments=[],
                author=SimpleNamespace(id=42, bot=False, name="Alice", display_name="Alice"),
                channel=SimpleNamespace(id=channel, name="support"),
                guild=None,
            )
            assert parse_discord_message(message, "chat", bot_user_id=42) is None
            inbound = parse_discord_message(message, "chat", bot_user_id=99)
            assert inbound is not None
            result = await kit.process_inbound(inbound)
            assert not result.blocked
            sent.assert_awaited_once()
            assert sent.await_args.kwargs["to"] == str(channel)
            echo = sent.await_args.args[0]
            assert echo.content.body == "echo: hello"
            assert echo.source.channel_id == "chat"
            assert echo.room_id == result.event.room_id
            sent.reset_mock()
        assert len(await kit.store.list_rooms()) == 2
    finally:
        await kit.close()


async def test_echo_ignores_other_channels_and_reports_refusal(
    caplog: pytest.LogCaptureFixture,
) -> None:
    from messaging import discord_bot as demo
    from roomkit import InboundMessage, ProviderResult, RoomKit, TextContent, WebSocketChannel
    from roomkit_providers.discord.bot import DiscordBot

    kit = RoomKit()
    bot = AsyncMock(spec=DiscordBot)
    bot.name = "Discord"
    bot.send.return_value = ProviderResult(success=False, error="private details")
    demo.register_echo(kit, "chat", bot)
    kit.register_channel(WebSocketChannel("web"))
    try:
        for channel_id in ("web", "chat"):
            result = await kit.process_inbound(
                InboundMessage(
                    channel_id=channel_id,
                    sender_id="42",
                    content=TextContent(body="hello"),
                    metadata={"channel_id": "987"},
                )
            )
            assert not result.blocked
            if channel_id == "web":
                bot.send.assert_not_awaited()
        bot.send.assert_awaited_once()
        assert "Discord echo failed" in caplog.text
        assert "private details" not in caplog.text
    finally:
        await kit.close()
