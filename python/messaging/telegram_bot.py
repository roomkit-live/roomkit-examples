"""Telegram Bot example — parse Telegram updates and read the Bot API.

This example sends no message. It simulates inbound webhooks with hardcoded
JSON and routes them into a room, then calls the read-only Bot API (getMe,
and getFile when TELEGRAM_FILE_ID is set). To send, attach the Telegram
channel with ``metadata={"telegram_chat_id": ...}``: whatever the room then
broadcasts to that channel goes out through ``provider.send``. In production,
you would run a web server (FastAPI, Starlette, etc.) that receives real
webhooks from Telegram and feeds them into RoomKit.

It covers two inbound shapes: a text message and a voice note. A media update
carries no body of its own — what it carries is a ``file_id``, which only the
side holding the bot token can turn into bytes. That is the provider:
``get_file()`` resolves the id to a path, ``download_file()`` fetches it. What
you then do with those bytes (transcribe them, store them) is your
application's call — RoomKit does not pick an ASR engine for you.

It also shows ``parse_telegram_message()``, the layer below the webhook parser,
which reads a message without deciding who sent it; ``parse_telegram_update()``,
which tells apart the three forms an Update takes; ``mentions_bot()``, which
says whether a group message was addressed to the bot; and the Bot API surface
the provider carries — ``get_me()`` and the webhook lifecycle — so an
application never writes a second HTTP client for a token the provider holds.

Setup:
    1. Create a bot via @BotFather on Telegram — it gives you the bot token.
    2. Deploy a web server with a public HTTPS URL.
    3. Put one persistent random value in TELEGRAM_WEBHOOK_SECRET, pass it to
       TelegramConfig, then register your webhook:
         await provider.set_webhook("https://yourdomain.com/webhook/telegram",
                                    allowed_updates=[...])
    4. In your webhook endpoint, verify the header before parsing the body:
         raw = await request.body()
         header = request.headers.get("X-Telegram-Bot-Api-Secret-Token", "")
         if not provider.verify_signature(raw, header):
             raise HTTPException(status_code=403)
         messages = parse_telegram_webhook(payload, channel_id="tg-main")
         for msg in messages:
             await kit.process_inbound(msg)

    Users interact with your bot by searching its username on Telegram,
    tapping Start, and sending messages. Telegram forwards each message
    to your webhook URL as a JSON POST.

Run offline with a local Bot API server and synthetic credentials:
    uv run --locked --extra providers python -m messaging.telegram_bot --offline

Run against Telegram with:
    TELEGRAM_BOT_TOKEN=... uv run --locked --extra providers python -m messaging.telegram_bot

    The simulated file_id is made up, so the demo only prints what the parser
    extracted. To exercise the real download path, send a voice note to your
    bot, read the file_id off the update, and set TELEGRAM_FILE_ID to it.

    Set TELEGRAM_WEBHOOK_URL to also register a webhook and tear it down again.
    That one writes to your real bot; the rest of the demo only reads.

Requires:
    pip install "roomkit-providers>=0.6.0"
"""

from __future__ import annotations

import argparse
import asyncio
import os

from roomkit import RoomKit, WebSocketChannel
from roomkit.channels import TelegramChannel
from roomkit_providers.telegram.botapi import (
    TelegramBot,
    TelegramConfig,
    mentions_bot,
    parse_telegram_message,
    parse_telegram_update,
    parse_telegram_webhook,
)

from shared import require_env
from shared.local_delivery import direct_loopback, local_delivery

SENDER = {"id": 123456789, "is_bot": False, "first_name": "Alice"}
CHAT = {"id": 123456789, "first_name": "Alice", "type": "private"}


def local_bot(path: bytes, body: bytes) -> bytes | None:
    if path == b"/botdemo/getMe" and body == b"{}":
        return b'{"ok":true,"result":{"id":42,"is_bot":true,"first_name":"Demo","username":"demo_bot"}}'
    return None


async def main(*, offline: bool = False) -> None:
    if offline:
        async with local_delivery(local_bot) as url, RoomKit() as kit:
            config = TelegramConfig(bot_token="demo", api_base_url=url)
            with direct_loopback():
                bot = TelegramBot(config)
            await run(kit, bot)
        return

    # --- Configuration -------------------------------------------------------
    webhook_url = os.environ.get("TELEGRAM_WEBHOOK_URL")
    required = ["TELEGRAM_BOT_TOKEN"]
    if webhook_url:
        required.append("TELEGRAM_WEBHOOK_SECRET")
    env = require_env(*required)

    config = TelegramConfig(
        bot_token=env["TELEGRAM_BOT_TOKEN"],
        webhook_secret=env.get("TELEGRAM_WEBHOOK_SECRET"),
    )
    async with RoomKit() as kit:
        await run(kit, TelegramBot(config), webhook_url, os.environ.get("TELEGRAM_FILE_ID"))


async def run(
    kit: RoomKit, provider: TelegramBot, webhook_url: str | None = None, file_id: str | None = None
) -> None:
    telegram = TelegramChannel("tg-main", provider=provider)
    ws = WebSocketChannel("ws-agent")
    kit.register_channel(telegram)
    kit.register_channel(ws)

    await kit.create_room(room_id="demo-room")
    await kit.attach_channel(
        "demo-room",
        "tg-main",
        metadata={"telegram_chat_id": "CHAT_ID"},
    )
    await kit.attach_channel("demo-room", "ws-agent")

    await inbound_examples(kit)
    if file_id:
        await download(provider, file_id)
    await bot_examples(provider, webhook_url)

    events = await kit.store.list_events("demo-room")
    print(f"\nRoom history ({len(events)} events):")
    for ev in events:
        print(f"  [{ev.source.channel_id}] {ev.content.body}")  # type: ignore[union-attr]


async def inbound_examples(kit: RoomKit) -> None:
    # In production you'd receive this JSON from your webhook endpoint.

    raw_webhooks = [
        {
            "update_id": 100000001,
            "message": {
                "message_id": 42,
                "from": SENDER,
                "chat": CHAT,
                "date": 1700000000,
                "text": "Hello from Telegram!",
            },
        },
        # A voice note: no text, no caption. The body is empty on purpose —
        # the file_id is the message.
        {
            "update_id": 100000002,
            "message": {
                "message_id": 43,
                "from": SENDER,
                "chat": CHAT,
                "date": 1700000001,
                "voice": {
                    "duration": 4,
                    "mime_type": "audio/ogg",
                    "file_id": "AwACAgIAAxkBAAIC-made-up-for-the-demo",
                    "file_unique_id": "AgADbQ4AAlOZAUo",
                    "file_size": 12834,
                },
            },
        },
    ]

    for raw_webhook in raw_webhooks:
        for inbound in parse_telegram_webhook(raw_webhook, channel_id="tg-main"):
            print(f"Parsed inbound from {inbound.sender_id}: {inbound.content.body!r}")  # type: ignore[union-attr]
            if "file_id" in inbound.metadata:
                print(
                    f"  {inbound.metadata['media_type']} file_id="
                    f"{inbound.metadata['file_id']} "
                    f"duration={inbound.metadata.get('duration')}s "
                    f"size={inbound.metadata.get('file_size')}B"
                )
            result = await kit.process_inbound(inbound, room_id="demo-room")
            print(f"  Processed: blocked={result.blocked}")

    # --- Parsing without attribution -----------------------------------------
    # parse_telegram_webhook decides the sender is message.from.id. That rule is
    # not universal: under a one-bot-per-user model a DM belongs to the bot's
    # owner, not to the account that typed it. parse_telegram_message is the
    # layer below — it says what the message contains and leaves who sent it
    # to you, so reading a file_id never costs you your identity model.
    parts = parse_telegram_message(raw_webhooks[1]["message"])
    if parts:
        print(
            f"\nLow-level parse: media_type={parts.metadata['media_type']} "
            f"telegram sender={parts.sender_id} (yours to override)"
        )


async def download(provider: TelegramBot, file_id: str) -> None:
    file_path = await provider.get_file(file_id)
    if file_path:
        audio = await provider.download_file(file_path)
        print(f"Downloaded {len(audio or b'')} bytes")
    else:
        print("getFile failed")


async def bot_examples(provider: TelegramBot, webhook_url: str | None) -> None:
    # --- Who is this bot? ----------------------------------------------------
    # getMe is the call that tells a good token from a typo. Every Bot API call
    # answers the same way — a ProviderResult — so a refusal (telegram_401) and
    # an unreachable Telegram (timeout) are told apart without parsing strings.
    me = await provider.get_me()
    if me.success:
        bot = me.metadata["result"]
        bot_username, bot_id = bot.get("username"), bot.get("id")
        print(f"\ngetMe -> @{bot_username} (id={bot_id})")
    else:
        bot_username, bot_id = None, None
        print(f"\ngetMe failed: {me.error} — {me.metadata.get('description', '')}")

    # --- Webhook lifecycle ---------------------------------------------------
    # The secret is echoed back on every request in the
    # X-Telegram-Bot-Api-Secret-Token header, which provider.verify_signature
    # checks. allowed_updates is not optional in practice: Telegram's own
    # default leaves out callback_query, so a bot with buttons must ask for it.
    if webhook_url:
        registered = await provider.set_webhook(
            webhook_url,
            allowed_updates=["message", "edited_message", "callback_query"],
        )
        print(f"\nsetWebhook success={registered.success}")
        if not registered.success:
            # Telegram's own words say which rule was broken — HTTPS required,
            # host unreachable — where the error code alone would not.
            print(f"  {registered.error}: {registered.metadata.get('description', '')}")
        else:
            removed = await provider.delete_webhook()
            print(f"deleteWebhook success={removed.success}")

    other_updates(bot_username, bot_id)


def other_updates(bot_username: str | None, bot_id: int | None) -> None:
    # --- The other two update forms ------------------------------------------
    # parse_telegram_update says which form arrived. A button press carries no
    # message of its own — what it carries is callback_data, posted by whoever
    # pressed the button, so treat what it names as a claim to check.
    press = parse_telegram_update(
        {
            "update_id": 100000003,
            "callback_query": {
                "id": "4382bfdwdsb323b2d9",
                "from": SENDER,
                "data": "approve:7f3a",
                "message": {"message_id": 44, "chat": CHAT, "text": "Approve the draft?"},
            },
        }
    )
    if press and press.callback:
        cb = press.callback
        print(f"\nButton press: data={cb.data!r} by {cb.sender_id} on message {cb.message_id}")
        print(f"  answer it with: await provider.answer_callback_query({cb.id!r}, 'Approved.')")

    # --- Was that group message for us? --------------------------------------
    # mentions_bot gives the fact. Whether a group answers only when addressed
    # is your policy, not the kit's. The emoji is the point: entity offsets
    # count UTF-16 code units, so a code-point slice would read the wrong
    # substring and miss the mention entirely.
    group_message = {
        "message_id": 45,
        "from": SENDER,
        "chat": {"id": -1001234567890, "type": "supergroup", "title": "Team"},
        "text": f"🎉 @{bot_username or 'your_bot'} can you summarise this?",
        "entities": [
            {"type": "mention", "offset": 3, "length": len(bot_username or "your_bot") + 1}
        ],
    }
    addressed = mentions_bot(group_message, bot_username=bot_username, bot_id=bot_id)
    print(f"\nGroup message addressed to the bot: {addressed}")


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description="Read Telegram updates and inspect a bot.")
    parser.add_argument("--offline", action="store_true", help="Use a local Bot API simulation")
    asyncio.run(main(offline=parser.parse_args().offline))
