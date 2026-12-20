"""VoiceMeUp SMS example — parse an inbound VoiceMeUp webhook into a room.

Offline demo: the provider is built with placeholder sandbox credentials and
only its webhook parser is used, so nothing is sent and no network call is
made. To send SMS for real, use your VoiceMeUp credentials and attach the SMS
channel with the recipient's number (``metadata={"phone_number": "+1..."}``):
whatever the room then broadcasts to that channel goes out through
``provider.send``.

Run with:
    uv run --locked --extra providers python -m messaging.voicemeup_sms
"""

from __future__ import annotations

import asyncio

from roomkit import RoomKit, SMSChannel, WebSocketChannel
from roomkit_providers.sms.voicemeup import VoiceMeUpConfig, VoiceMeUpSMS


async def main() -> None:
    # --- Configuration -------------------------------------------------------
    config = VoiceMeUpConfig(
        username="demo_user",
        auth_token="demo_token",
        from_number="+15145551234",
        environment="sandbox",
    )
    provider = VoiceMeUpSMS(config)

    # --- RoomKit setup -------------------------------------------------------
    kit = RoomKit()
    sms = SMSChannel("sms-main", provider=provider, from_number=config.from_number)
    ws = WebSocketChannel("ws-agent")
    kit.register_channel(sms)
    kit.register_channel(ws)

    await kit.create_room(room_id="demo-room")
    await kit.attach_channel("demo-room", "sms-main")
    await kit.attach_channel("demo-room", "ws-agent")

    print(f"VoiceMeUp environment: {config.environment}")
    print(f"From number: {config.from_number}")

    # --- Simulate inbound webhook --------------------------------------------
    raw_webhook = {
        "message": "Hello from the outside!",
        "source_number": "+15145559999",
        "destination_number": "+15145551234",
        "direction": "inbound",
        "sms_hash": "example-hash-001",
        "datetime_transmission": "2026-01-27T14:30:00Z",
    }

    inbound = provider.parse_inbound(raw_webhook, channel_id="sms-main")
    if inbound is None:
        raise RuntimeError("Expected a complete SMS in the demo payload")
    print(f"\nParsed inbound message from {inbound.sender_id}:")
    print(f"  Body: {inbound.content.body}")  # type: ignore[union-attr]
    print(f"  External ID: {inbound.external_id}")
    print(f"  Metadata: {inbound.metadata}")

    result = await kit.process_inbound(inbound, room_id="demo-room")
    print(f"  Processed: blocked={result.blocked}")

    # --- Show conversation history -------------------------------------------
    events = await kit.store.list_events("demo-room")
    print(f"\nRoom history ({len(events)} events):")
    for ev in events:
        print(f"  [{ev.source.channel_id}] {ev.content.body}")  # type: ignore[union-attr]

    await kit.close()  # also closes the provider's HTTP client
    print("\nDone.")


if __name__ == "__main__":
    asyncio.run(main())
