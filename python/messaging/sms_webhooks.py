"""Receive one SMS in four vendor formats, offline and without credentials.

Run from python/ with:
    uv run --locked --extra providers python -m messaging.sms_webhooks
"""

from __future__ import annotations

import asyncio

from roomkit import RoomKit, SMSChannel, TextContent
from roomkit.providers.sms import MockSMSProvider
from roomkit_providers.sms import extract_sms_meta

SENDER = "+15145550101"
RECIPIENT = "+15145550102"
TEXT = "Is my order ready?"

# Synthetic, already trusted payloads. Authenticate real requests before parsing.
WEBHOOKS = {
    "twilio": {"From": SENDER, "To": RECIPIENT, "Body": TEXT, "MessageSid": "SM1"},
    "telnyx": {
        "data": {
            "event_type": "message.received",
            "payload": {
                "id": "t1",
                "direction": "inbound",
                "from": {"phone_number": SENDER},
                "to": [{"phone_number": RECIPIENT}],
                "text": TEXT,
            },
        }
    },
    "sinch": {"from": SENDER, "to": RECIPIENT, "body": TEXT, "id": "s1"},
    "voicemeup": {
        "source_number": SENDER,
        "destination_number": RECIPIENT,
        "message": TEXT,
        "direction": "inbound",
        "sms_hash": "v1",
    },
}


async def main() -> None:
    async with RoomKit() as kit:
        for vendor, payload in WEBHOOKS.items():
            # Each native reader produces the same SDK metadata type.
            meta = extract_sms_meta(vendor, payload)
            channel_id = f"sms-{vendor}"
            kit.register_channel(SMSChannel(channel_id, provider=MockSMSProvider()))
            message = meta.to_inbound(channel_id)
            result = await kit.process_inbound(message)
            if result.event is None or not isinstance(result.event.content, TextContent):
                raise RuntimeError(f"{vendor} webhook did not reach its room")
            print(
                f"{vendor}: {message.sender_id} -> {meta.recipient} | {result.event.content.body}"
            )


if __name__ == "__main__":
    asyncio.run(main())
