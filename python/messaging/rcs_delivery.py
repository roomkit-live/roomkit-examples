"""Compare Twilio RCS-only delivery and Telnyx SMS fallback on loopback.

Run from python/ with:
    uv run --locked --extra providers python -m messaging.rcs_delivery

The native providers make real HTTP requests to this process. The replies
are synthetic. No accounts, public network access or handsets are needed.
"""

from __future__ import annotations

import asyncio
import json
from email.parser import BytesParser
from urllib.parse import parse_qs

from roomkit import (
    ChannelBinding,
    ChannelType,
    EventSource,
    RCSChannel,
    Room,
    RoomContext,
    RoomEvent,
    TextContent,
)
from roomkit.providers.rcs import RCSDeliveryResult, RCSProvider
from roomkit_providers.rcs.telnyx import TelnyxRCS, TelnyxRCSConfig
from roomkit_providers.rcs.twilio import TwilioRCS, TwilioRCSConfig

RECIPIENT = "+15145550101"
TEXT = "Your order is ready."


async def deliver(provider: RCSProvider, *, fallback: bool) -> RCSDeliveryResult:
    channel = RCSChannel("notifications", provider=provider, fallback=fallback)
    room = Room(id="orders")
    binding = ChannelBinding(
        room_id=room.id,
        channel_id=channel.channel_id,
        channel_type=ChannelType.RCS,
        metadata=channel.recipient_metadata(RECIPIENT),
    )
    event = RoomEvent(
        room_id=room.id,
        source=EventSource(channel_id="app", channel_type=ChannelType.WEBSOCKET),
        content=TextContent(body=TEXT),
    )
    output = await channel.deliver(event, binding, RoomContext(room=room))
    if not isinstance(output.provider_result, RCSDeliveryResult):
        raise RuntimeError("Missing RCS delivery result")
    return output.provider_result


async def simulate_vendor(reader: asyncio.StreamReader, writer: asyncio.StreamWriter) -> None:
    """Show what each provider actually sent and return a sample acceptance."""
    try:
        async with asyncio.timeout(5):
            path = (await reader.readline()).split()[1]
            headers = BytesParser().parsebytes(await reader.readuntil(b"\r\n\r\n"))
            body = await reader.readexactly(int(headers["Content-Length"]))
            if path == b"/2010-04-01/Accounts/AC1/Messages.json":
                form = parse_qs(body.decode())
                print(f"Twilio recipient: {form['To'][0]} | {form['Body'][0]}")
                reply = b'{"sid":"SM1","status":"accepted"}'
            elif path == b"/v2/messages":
                message = json.loads(body)
                print(f"Telnyx recipient: {message['to']} | {message['text']}")
                reply = b'{"data":{"id":"msg1","type":"SMS"}}'
            else:
                return
            writer.write(
                b"HTTP/1.1 200 OK\r\nContent-Type: application/json\r\nConnection: close\r\n"
                + f"Content-Length: {len(reply)}\r\n\r\n".encode()
                + reply
            )
            await writer.drain()
    finally:
        writer.close()
        await writer.wait_closed()


async def main() -> None:
    async with await asyncio.start_server(simulate_vendor, "127.0.0.1", 0) as server:
        url = f"http://127.0.0.1:{server.sockets[0].getsockname()[1]}"
        twilio = TwilioRCS(
            TwilioRCSConfig(
                api_base_url=url, account_sid="AC1", auth_token="demo", messaging_service_sid="MG1"
            )
        )
        try:
            # The initial response confirms acceptance. Use a status callback for delivery.
            accepted = await deliver(twilio, fallback=False)
            print(f"Twilio accepted: {accepted.provider_message_id}")
        finally:
            await twilio.close()

        # Telnyx uses the same /v2/messages request for either fallback setting.
        telnyx = TelnyxRCS(TelnyxRCSConfig(api_base_url=url, api_key="demo", agent_id="shop"))
        try:
            result = await deliver(telnyx, fallback=True)
            print(f"Telnyx result: {result.channel_used} | fallback={result.fallback}")
        finally:
            await telnyx.close()


if __name__ == "__main__":
    asyncio.run(main())
