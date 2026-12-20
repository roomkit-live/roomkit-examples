"""Verify a signed Facebook Messenger webhook and deliver a reply on loopback.

Run from python/ with:
    uv run --locked --extra providers python -m messaging.facebook_messenger

Both the signed request and the Graph response are simulated locally.
No Facebook account or real token is required.
"""

from __future__ import annotations

import asyncio
import hmac
import json

from roomkit import InboundMessage, MessengerChannel, RoomKit, TextContent, WebSocketChannel
from roomkit_providers.messenger.facebook import (
    FacebookMessenger,
    MessengerConfig,
    parse_messenger_webhook,
)

from shared.local_delivery import local_delivery


def simulate_graph(path: bytes, body: bytes) -> bytes | None:
    """Display the request received by the local Send API."""
    if path != b"/v21.0/me/messages":
        return None
    message = json.loads(body)
    print(f"Graph received for {message['recipient']['id']}: {message['message']['text']}")
    return b'{"recipient_id":"USER_PSID","message_id":"mid.reply"}'


def sample_webhook(secret: str) -> tuple[bytes, str]:
    events = [
        {"sender": {"id": "USER_PSID"}, "read": {"watermark": 1700000000000}},
        {
            "sender": {"id": "USER_PSID"},
            "recipient": {"id": "PAGE_ID"},
            "timestamp": 1700000000001,
            "message": {"mid": "mid.example", "text": "Hello from Messenger!"},
        },
    ]
    body = json.dumps({"object": "page", "entry": [{"messaging": events}]}).encode()
    return body, "sha256=" + hmac.digest(secret.encode(), body, "sha256").hex()


async def receive(kit: RoomKit, provider: FacebookMessenger, body: bytes, signature: str) -> None:
    # Use the original body and X-Hub-Signature-256 header before parsing JSON.
    if not provider.verify_signature(body, signature):
        raise PermissionError("Invalid Messenger signature")
    for message in parse_messenger_webhook(json.loads(body), channel_id="msg-main"):
        if isinstance(message.content, TextContent):
            print(f"Verified from {message.sender_id}: {message.content.body}")
        await kit.process_inbound(message, room_id="demo-room")


async def main() -> None:
    async with local_delivery(simulate_graph) as url, RoomKit() as kit:
        secret = "demo-only"
        provider = FacebookMessenger(
            MessengerConfig(api_base_url=url, page_access_token="demo", app_secret=secret)
        )
        kit.register_channel(MessengerChannel("msg-main", provider=provider))
        kit.register_channel(WebSocketChannel("ws-agent"))
        await kit.create_room(room_id="demo-room")
        await kit.attach_channel(
            "demo-room", "msg-main", metadata={"facebook_user_id": "USER_PSID"}
        )
        await kit.attach_channel("demo-room", "ws-agent")
        await receive(kit, provider, *sample_webhook(secret))

        reply = await kit.process_inbound(
            InboundMessage(
                channel_id="ws-agent",
                sender_id="agent",
                content=TextContent(body="Hi! How can I help?"),
            ),
            room_id="demo-room",
        )
        print(f"Messenger delivery: {reply.delivery_results['msg-main'].status}")
        events = await kit.store.list_events("demo-room")
        print(f"Room history: {len(events)} events")


if __name__ == "__main__":
    asyncio.run(main())
