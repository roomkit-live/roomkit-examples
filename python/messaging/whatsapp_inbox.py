"""Receive live WhatsApp texts through RoomKit on a linked test account.

Run from python/ after linking a device with whatsapp_personal.py --pair.
    uv run --locked --extra whatsapp-personal python -m messaging.whatsapp_inbox ~/.roomkit/whatsapp

Expect one notice per new incoming text. No outbound message is sent.
"""

from __future__ import annotations

import argparse
import asyncio
from pathlib import Path

from roomkit import HookResult, HookTrigger, RoomContext, RoomEvent, RoomKit, TextContent
from roomkit_providers.whatsapp.personal import (
    WhatsAppDevice,
    WhatsAppPersonalProvider,
    WhatsAppPersonalSourceProvider,
)

from shared import wait_for_stop


async def listen(device: WhatsAppDevice, *, show_text: bool) -> None:
    if not device.account:
        raise SystemExit("Link a test account with whatsapp_personal.py --pair first.")
    source = WhatsAppPersonalSourceProvider(device, live_only=True)
    async with RoomKit() as kit:
        kit.register_channel(WhatsAppPersonalProvider(source).channel())

        @kit.hook(HookTrigger.AFTER_BROADCAST)
        async def received(event: RoomEvent, ctx: RoomContext) -> HookResult:
            if event.source.channel_id == source.channel_id and isinstance(
                event.content, TextContent
            ):
                print(
                    f"Received {event.content.body!r}" if show_text else "Received a private text."
                )
            return HookResult.allow()

        await kit.attach_source(source.channel_id, source)
        print("Waiting for private texts. Press Ctrl+C to stop.")
        await wait_for_stop()


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("directory", type=Path, help="Private linked-device directory")
    parser.add_argument("--show-text", action="store_true", help="Print incoming private texts")
    args = parser.parse_args()
    asyncio.run(listen(WhatsAppDevice(args.directory.expanduser()), show_text=args.show_text))


if __name__ == "__main__":
    main()
