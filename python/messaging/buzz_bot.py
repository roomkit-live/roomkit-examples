"""Buzz bot example — a RoomKit agent on a Buzz (Nostr) relay.

The WebSocket listener and HTTP sender share one Nostr identity.

- **Threaded echo** — the reply carries ``channel_data.thread_id`` (the NIP-10
  thread root), so it lands in the sender's thread instead of top-level.
- **Reactions** — every inbound message gets a 👀 reaction; reactions from
  other members are surfaced through the source's ``on_event`` callback,
  outside the message pipeline (same contract as Discord and WhatsApp).
- **Live traffic only** — the relay replays recent channel history on every
  subscribe; messages older than this process are recorded but not answered.

Setup:
    The agent's Nostr key must be a member of the target Buzz community. Create
    an invite in the Buzz app (Community > Members > Create invite link) and
    claim it once for the agent key (``buzzkit``'s ``claim_invite``), then copy
    the channel UUID.

Requires:
    pip install roomkit "roomkit-providers>=0.2.0"

Run with:
    BUZZ_RELAY_URL=wss://your-community.communities.buzz.xyz \
    BUZZ_PRIVATE_KEY=nsec1... \
    BUZZ_CHANNEL_ID='<relay-channel-uuid>' \
    uv run --locked --extra providers python -m messaging.buzz_bot

Environment variables:
    BUZZ_RELAY_URL    (required) Buzz relay WebSocket URL
    BUZZ_PRIVATE_KEY  (required) agent secret key (hex or nsec…), the name
                      ``BuzzConfig.from_env()`` reads
    BUZZ_CHANNEL_ID   (required) relay channel UUID to serve
"""

from __future__ import annotations

import asyncio

from roomkit import RoomKit
from roomkit_providers.buzz.relay import BuzzConfig, BuzzRelay

from shared import require_env, run_until_stopped, setup_logging
from shared.buzz_echo import quiet_bridge_logs, register_echo

logger = setup_logging("buzz_bot")


async def main() -> None:
    env = require_env("BUZZ_RELAY_URL", "BUZZ_PRIVATE_KEY", "BUZZ_CHANNEL_ID")
    channel_id = "buzz-main"
    relay_channel_id = env["BUZZ_CHANNEL_ID"]

    # --- Source + Provider + Channel -----------------------------------------
    # ``on_event`` receives reaction add/remove dicts out of band; providing it
    # widens the subscription to kinds 9 + 7 + 5.
    def on_relay_event(data: dict) -> None:
        logger.info("Reaction %s", data["action"])

    config = BuzzConfig(relay_url=env["BUZZ_RELAY_URL"], private_key=env["BUZZ_PRIVATE_KEY"])
    source = BuzzRelay(
        config,
        channel_id=channel_id,
        relay_channel_id=relay_channel_id,
        on_event=on_relay_event,
    )

    kit = RoomKit()
    with quiet_bridge_logs():
        try:
            await register_echo(
                kit, source, room_id="buzz-echo", relay_channel_id=relay_channel_id, react=True
            )
            await kit.attach_source(channel_id, source, auto_restart=True)
            logger.info("Buzz source attached. Press Ctrl+C to stop.")
        except BaseException:
            await kit.close()
            raise
        await run_until_stopped(kit)


if __name__ == "__main__":
    asyncio.run(main())
