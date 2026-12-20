"""Route an HTTP webhook into RoomKit and reply to its sender.

Run offline with the native parser and the SDK's recording mock:

    uv run --locked --extra providers python -m messaging.http_webhook

To post one sample reply to your own public endpoint, set
HTTP_WEBHOOK_URL and optionally HTTP_WEBHOOK_SECRET, then add --send.
A real inbound endpoint must authenticate requests before parsing them.
"""

from __future__ import annotations

import argparse
import asyncio
import os

from roomkit import InboundMessage, RoomKit, TextContent, WebSocketChannel
from roomkit.channels import HTTPChannel
from roomkit.providers.http import HTTPProvider, MockHTTPProvider, parse_http_webhook
from roomkit_providers.http.webhook import HTTPProviderConfig, WebhookHTTP


async def main(*, send: bool = False) -> None:
    provider: HTTPProvider
    if send:
        config = HTTPProviderConfig(
            webhook_url=os.environ["HTTP_WEBHOOK_URL"],
            secret=os.environ.get("HTTP_WEBHOOK_SECRET"),
        )
        provider = WebhookHTTP(config)
    else:
        provider = MockHTTPProvider()
    kit = RoomKit()
    try:
        await exchange(kit, provider)
    finally:
        await kit.close()


async def exchange(kit: RoomKit, provider: HTTPProvider) -> None:
    """Route one inbound body and the agent's response through the room."""
    http_channel = HTTPChannel("http-main", provider=provider)
    ws = WebSocketChannel("ws-agent")
    kit.register_channel(http_channel)
    kit.register_channel(ws)

    await kit.create_room(room_id="demo-room")
    # The recipient of what the room sends over HTTP.
    await kit.attach_channel(
        "demo-room",
        "http-main",
        metadata={"recipient_id": "user-123"},
    )
    await kit.attach_channel("demo-room", "ws-agent")

    # --- Simulate inbound webhook --------------------------------------------
    raw_payload = {
        "sender_id": "user-123",
        "body": "Hello from HTTP!",
        "external_id": "msg-001",
    }

    inbound = parse_http_webhook(raw_payload, channel_id="http-main")
    print(f"Parsed inbound from {inbound.sender_id}: {inbound.content.body}")  # type: ignore[union-attr]
    result = await kit.process_inbound(inbound, room_id="demo-room")
    print(f"  Processed: blocked={result.blocked}")

    # --- Agent replies: the room delivers it over HTTP -----------------------
    reply = await kit.process_inbound(
        InboundMessage(
            channel_id="ws-agent",
            sender_id="agent",
            content=TextContent(body="Thanks, we received your message."),
        ),
        room_id="demo-room",
    )
    outcome = reply.delivery_results.get("http-main")
    if outcome is None or outcome.status == "failed":
        raise RuntimeError("Webhook reply failed")
    print(f"\nReply on http-main: {outcome.status}")
    if isinstance(provider, MockHTTPProvider):
        for sent in provider.sent:
            print(f"  HTTP send to={sent['to']}: {sent['event'].content.body}")

    # --- Show conversation history -------------------------------------------
    events = await kit.store.list_events("demo-room")
    print(f"\nRoom history ({len(events)} events):")
    for ev in events:
        print(f"  [{ev.source.channel_id}] {ev.content.body}")  # type: ignore[union-attr]


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--send", action="store_true", help="Post one reply to HTTP_WEBHOOK_URL.")
    args = parser.parse_args()
    if args.send and not os.environ.get("HTTP_WEBHOOK_URL"):
        parser.error("--send requires HTTP_WEBHOOK_URL")
    asyncio.run(main(send=args.send))
