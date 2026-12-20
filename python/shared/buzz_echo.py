"""Share a native Buzz connection between a room and its echo hook."""

from __future__ import annotations

import logging
import time

from roomkit import (
    BuzzChannel,
    ChannelType,
    EventSource,
    HookExecution,
    HookResult,
    HookTrigger,
    RoomContext,
    RoomEvent,
    RoomKit,
    TextContent,
)
from roomkit.models import ChannelData
from roomkit_providers.buzz.relay import Buzz, BuzzRelay

logger = logging.getLogger(__name__)


async def register_echo(
    kit: RoomKit,
    source: BuzzRelay,
    *,
    room_id: str,
    relay_channel_id: str,
    react: bool = False,
) -> None:
    """Bind one group conversation and answer live text in its original thread."""
    channel_id = source.channel_id
    provider = Buzz(source)
    kit.register_channel(BuzzChannel(channel_id, provider=provider))
    await kit.create_room(room_id=room_id)
    await kit.attach_channel(
        room_id, channel_id, group=True, metadata={"buzz_channel_id": relay_channel_id}
    )
    started_at = int(time.time())

    @kit.hook(
        HookTrigger.AFTER_BROADCAST,
        execution=HookExecution.ASYNC,
        channel_ids={channel_id},
        name="echo_reply",
    )
    async def echo_reply(event: RoomEvent, ctx: RoomContext) -> HookResult:
        # The relay also sends recent history when a subscription starts.
        if (
            event.room_id != room_id
            or event.metadata.get("buzz_channel_id") != relay_channel_id
            or int(event.metadata.get("nostr_created_at") or 0) < started_at
            or not isinstance(event.content, TextContent)
        ):
            return HookResult.allow()

        message_id = event.source.external_id
        if react and message_id:
            reaction = await provider.send_reaction(message_id, "👀")
            if not reaction.success:
                logger.warning("Buzz reaction failed")

        reply = RoomEvent(
            room_id=room_id,
            source=EventSource(channel_id=channel_id, channel_type=ChannelType.BUZZ),
            content=TextContent(body=f"echo: {event.content.body}"),
            channel_data=ChannelData(thread_id=event.channel_data.thread_id or message_id),
        )
        result = await provider.send(reply, to=relay_channel_id)
        if not result.success:
            logger.warning("Buzz echo failed")
        return HookResult.allow()
