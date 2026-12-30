"""A first-class Buzz agent, powered by the ``roomkit_providers.buzz.agent`` runner.

What "first-class" means here is the lifecycle contract every Buzz agent is
expected to honor, however it was launched:

- **Presence is the status** — kind-20001 heartbeats while serving, an
  explicit ``offline`` on any deliberate stop (no stale green dot).
- **The owner's ``!shutdown`` works** — a kind-9 message mentioning the
  agent, authored by the owner proven by the NIP-OA auth tag, stops it
  gracefully instead of being answered by the AI. ``!cancel``/``!rotate``
  are consumed and surfaced, never fed to the model.
- **Opt-in inactivity bound** — with ``--exit-after-inactivity`` semantics:
  no traffic for that long, the agent reaps itself through the same
  graceful path.
- **Intentional exit is final and clean** — SIGTERM, ``!shutdown`` and the
  inactivity reaper all drain through ``kit.close()`` and the process exits
  ``0``, so a supervisor with restart-on-failure never resurrects a stop
  the owner meant.

The identity comes from the reserved environment triplet every Buzz launcher
uses, so this very script is deployable by a bash one-liner, a systemd unit,
or a container entrypoint.

Requires:
    pip install roomkit "roomkit-providers>=0.32.0"

Run with:
    BUZZ_RELAY_URL=wss://your-community.communities.buzz.xyz \
    BUZZ_PRIVATE_KEY=nsec1... \
    BUZZ_AUTH_TAG='["auth","<owner-pubkey>","","<sig>"]' \
    BUZZ_CHANNEL_ID='<relay-channel-uuid>' \
    uv run --locked --extra providers python -m messaging.buzz_agent

The auth tag is the owner's attestation over the agent's pubkey
(``buzzkit.compute_auth_tag(owner_nsec, agent_pubkey_hex)``); without it (or
an explicit ``owner_pubkey=``), owner commands stay inert — fail-closed.

Environment variables:
    BUZZ_RELAY_URL              (required) Buzz relay WebSocket URL
    BUZZ_PRIVATE_KEY            (required) agent secret key (hex or nsec…)
    BUZZ_CHANNEL_ID             (required) relay channel UUID to serve
    BUZZ_AUTH_TAG               NIP-OA owner attestation tag JSON (optional)
    BUZZ_EXIT_AFTER_INACTIVITY  seconds without traffic before the agent
                                stops itself (optional, 0 = never)
"""

from __future__ import annotations

import asyncio
import os
import sys

from roomkit import RoomKit
from roomkit_providers.buzz.agent import BuzzAgent
from roomkit_providers.buzz.relay import BuzzConfig, BuzzRelay

from shared import require_env, setup_logging
from shared.buzz_echo import quiet_bridge_logs, register_echo

logger = setup_logging("buzz_agent")


async def main() -> int:
    env = require_env("BUZZ_RELAY_URL", "BUZZ_PRIVATE_KEY", "BUZZ_CHANNEL_ID")
    channel_id = "buzz-main"
    relay_channel_id = env["BUZZ_CHANNEL_ID"]

    # Identity from the reserved triplet (BUZZ_PRIVATE_KEY / BUZZ_RELAY_URL /
    # BUZZ_AUTH_TAG) — fail-closed: no key, no agent.
    config = BuzzConfig.from_env()
    source = BuzzRelay(config, channel_id, relay_channel_id=relay_channel_id)

    kit = RoomKit()
    await register_echo(kit, source, room_id="buzz-agent", relay_channel_id=relay_channel_id)

    # --- Lifecycle: the agent's, not yours ----------------------------------
    agent = BuzzAgent(
        kit,
        [source],
        exit_after_inactivity=float(os.environ.get("BUZZ_EXIT_AFTER_INACTIVITY", "0")) or None,
    )
    with quiet_bridge_logs():
        cause = await agent.run()  # blocks: owner !shutdown / SIGTERM / inactivity
    logger.info("Agent stopped: %s", cause)
    return 0  # every intentional path exits clean — supervisors must not restart it


if __name__ == "__main__":
    sys.exit(asyncio.run(main()))
