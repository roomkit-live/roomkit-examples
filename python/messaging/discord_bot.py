"""Discord bot example — bidirectional messaging via the gateway.

The native gateway receives messages over WebSocket. Its paired bot
uses the Discord REST API for replies.

Setup (Discord Developer Portal — https://discord.com/developers/applications):
    1. Create an application, then add a Bot to it and copy its token.
    2. Enable the **Message Content Intent** under Bot > Privileged Gateway
       Intents (otherwise inbound ``message.content`` arrives empty).
    3. Invite the bot to your server with the OAuth2 URL generator
       (scopes: ``bot``; permissions: View Channels, Send Messages,
       Read Message History, Add Reactions).

Requires:
    pip install roomkit "roomkit-providers>=0.6.0"

Run with:
    DISCORD_BOT_TOKEN=... uv run --locked --extra discord python -m messaging.discord_bot
"""

from __future__ import annotations

import asyncio

from roomkit import (
    ChannelType,
    DiscordChannel,
    EventSource,
    HookExecution,
    HookResult,
    HookTrigger,
    RoomContext,
    RoomEvent,
    RoomKit,
    TextContent,
)
from roomkit.models import MediaContent
from roomkit_providers.discord.bot import DiscordBot, DiscordConfig, DiscordGateway

from shared import require_env, run_until_stopped, setup_logging

logger = setup_logging("discord_bot")


async def main() -> None:
    env = require_env("DISCORD_BOT_TOKEN")
    channel_id = "discord-main"

    # --- Reaction lifecycle handler (not part of the message pipeline) -------
    async def on_discord_event(reaction: dict[str, str]) -> None:
        logger.info(
            "reaction %s %s on message %s",
            reaction["action"],
            reaction["emoji"],
            reaction["message_id"],
        )

    # --- Source + Provider + Channel -----------------------------------------
    config = DiscordConfig(bot_token=env["DISCORD_BOT_TOKEN"])
    source = DiscordGateway(config, channel_id=channel_id, on_event=on_discord_event)
    provider = DiscordBot(source)

    kit = RoomKit()
    register_echo(kit, channel_id, provider)
    await kit.attach_source(channel_id, source, auto_restart=True)
    logger.info("Discord gateway source attached (channel=%s)", channel_id)
    logger.info("Waiting for messages... Press Ctrl+C to stop.")
    await run_until_stopped(kit)


def register_echo(kit: RoomKit, channel_id: str, provider: DiscordBot) -> None:
    """Register the bot and reply in the originating Discord conversation."""
    kit.register_channel(DiscordChannel(channel_id, provider=provider))

    # --- Echo hook — reply in the same Discord channel -----------------------
    # The parser drops the bot's own messages, so echoing never loops.
    @kit.hook(
        HookTrigger.AFTER_BROADCAST,
        execution=HookExecution.ASYNC,
        name="echo_reply",
        channel_ids={channel_id},
    )
    async def echo_reply(event: RoomEvent, ctx: RoomContext) -> HookResult:
        name = event.metadata.get("author_name") or event.source.participant_id or "unknown"
        discord_channel = event.metadata.get("channel_id")
        c = event.content
        if isinstance(c, TextContent):
            logger.info("[%s] %s", name, c.body)
            if discord_channel:
                result = await provider.send(_reply(event, f"echo: {c.body}"), to=discord_channel)
                if not result.success:
                    logger.warning("Discord echo failed")
        elif isinstance(c, MediaContent):
            logger.info("[%s] %s %s", name, c.mime_type, c.url)
        else:
            logger.info("[%s] %s", name, type(c).__name__)
        return HookResult.allow()


def _reply(event: RoomEvent, text: str) -> RoomEvent:
    """Build a minimal outbound RoomEvent carrying ``text``."""
    return RoomEvent(
        room_id=event.room_id,
        source=EventSource(channel_id=event.source.channel_id, channel_type=ChannelType.DISCORD),
        content=TextContent(body=text),
    )


if __name__ == "__main__":
    asyncio.run(main())
