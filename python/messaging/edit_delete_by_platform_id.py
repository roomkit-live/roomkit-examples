"""Edit and delete a platform's message by the id the platform gave it.

A platform such as Telegram, Teams or WhatsApp changes a message by its own
id, not by RoomKit's event id (RFC §5.13, §6.6). A provider that says so,
``changes_by_provider_message_id``, makes its channel declare edits and
deletes; the channel's deliveries then keep the platform's ids on the event,
and a change reaches the provider's ``send()`` with them in
``target_provider_message_ids``. Shows:
- the ids a delivery kept, a success included
- an edit of a text sent as one message, handed natively with its id
- a message sent as several: its edit reaches the chat as its text form, a
  new message, and its delete names every id
- a WebSocket client, which changes by the event's id, handed every change

The native provider sends real HTTP requests to a local Bot API simulation.
The server prints their methods and platform IDs. No credentials are needed.

Run with:
    uv run --locked --extra providers python -m messaging.edit_delete_by_platform_id
"""

from __future__ import annotations

import asyncio
import json
from itertools import count

from roomkit import (
    EventType,
    RoomEvent,
    RoomKit,
    TelegramChannel,
    TextContent,
    WebSocketChannel,
)
from roomkit.models import CompositeContent, DeleteContent, EditContent, MediaContent
from roomkit_providers.telegram.botapi import TelegramBot, TelegramConfig

from shared.local_delivery import direct_loopback, local_delivery

ROOM = "support"


async def say(
    kit: RoomKit, content: TextContent | CompositeContent | EditContent | DeleteContent
) -> RoomEvent:
    event_type = EventType.MESSAGE
    if isinstance(content, EditContent):
        event_type = EventType.EDIT
    elif isinstance(content, DeleteContent):
        event_type = EventType.DELETE
    return await kit.send_event(
        ROOM, "agent-desk", content, event_type=event_type, participant_id="agent-1"
    )


async def main() -> None:
    ids = count(100)

    def reply(path: bytes, body: bytes) -> bytes | None:
        method = {
            b"/botdemo/sendMessage": "sendMessage",
            b"/botdemo/sendPhoto": "sendPhoto",
            b"/botdemo/editMessageText": "editMessageText",
            b"/botdemo/deleteMessages": "deleteMessages",
        }.get(path)
        if method is None:
            return None
        data = json.loads(body)
        request = f"   Telegram {method} chat={data['chat_id']}"
        if method == "deleteMessages":
            print(f"{request} ids={data['message_ids']}")
            return b'{"ok":true,"result":true}'
        if method == "editMessageText":
            message_id = data["message_id"]
            print(f"{request} id={message_id} text={data['text']!r}")
        else:
            message_id = next(ids)
            length = f" length={len(data['text'])}" if "text" in data else ""
            print(f"{request}{length} id={message_id}")
        return json.dumps({"ok": True, "result": {"message_id": message_id}}).encode()

    async with local_delivery(reply) as url, RoomKit() as kit:
        with direct_loopback():
            bot = TelegramBot(TelegramConfig(bot_token="demo", api_base_url=url))
        await demonstrate(kit, bot)


async def demonstrate(kit: RoomKit, bot: TelegramBot) -> None:
    desk = WebSocketChannel("agent-desk")
    client = WebSocketChannel("web-client")
    telegram = TelegramChannel("telegram", provider=bot)
    for channel in (desk, client, telegram):
        kit.register_channel(channel)

    async def web_client(_connection: str, event: RoomEvent) -> None:
        # A WebSocket client changes a message by the event's id: it is
        # handed every change natively, with no platform id.
        print(f"   web client: {event.type.value} {type(event.content).__name__}")

    client.register_connection("c1", web_client, room_id=ROOM)
    await kit.create_room(room_id=ROOM)
    for channel_id in ("agent-desk", "web-client"):
        await kit.attach_channel(ROOM, channel_id)
    await kit.attach_channel(ROOM, "telegram", metadata={telegram.recipient_key: "4242"})
    caps = telegram.capabilities()
    print(
        "Telegram declares edits and deletes by the platform's id:",
        caps.supports_edit,
        caps.supports_delete,
        caps.changes_by_provider_message_id,
    )

    print("\n1. A short message")
    hello = await say(kit, TextContent(body="Hello!"))
    stored = await kit.store.get_event(hello.id)
    assert stored is not None
    print("   kept:", stored.delivery_results["telegram"]["provider_message_id"])

    print("\n2. Its edit: native, with Telegram's id")
    await say(kit, EditContent(target_event_id=hello.id, new_content=TextContent(body="Hi!")))

    print("\n3. A message Telegram gets as two")
    order = CompositeContent(
        parts=[
            TextContent(body="Your order 1234 has shipped today."),
            MediaContent(url="https://example.com/parcel.jpg", mime_type="image/jpeg"),
        ]
    )
    original = await say(kit, order)
    print("\n4. Its edit: two messages cannot be rewritten as one, so a new message")
    fix = TextContent(body="Your order 1234 ships tomorrow.")
    await say(kit, EditContent(target_event_id=original.id, new_content=fix))

    print("\n5. Its delete: every message it was sent as")
    await say(kit, DeleteContent(target_event_id=original.id))


if __name__ == "__main__":
    asyncio.run(main())
