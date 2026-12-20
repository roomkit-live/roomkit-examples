"""Elastic Email example — send an email through Elastic Email.

This sends one real email. EMAIL_FROM must be a sender address verified in
your Elastic Email account.

Run with:
    ELASTIC_EMAIL_API_KEY=... EMAIL_FROM=you@yourdomain.com EMAIL_TO=friend@example.com \
        uv run --locked --extra providers python -m messaging.elasticemail

Environment variables:
    ELASTIC_EMAIL_API_KEY  Elastic Email API key (required)
    EMAIL_FROM             verified sender address (required)
    EMAIL_TO               recipient address (required)

Exits non-zero when Elastic Email refuses the send.
"""

from __future__ import annotations

import asyncio

from roomkit import RoomKit
from roomkit_providers.email.elasticemail import ElasticEmail, ElasticEmailConfig

from shared import require_env
from shared.email_delivery import broadcast_email


async def main() -> None:
    env = require_env("ELASTIC_EMAIL_API_KEY", "EMAIL_FROM", "EMAIL_TO")

    config = ElasticEmailConfig(
        api_key=env["ELASTIC_EMAIL_API_KEY"],
        from_email=env["EMAIL_FROM"],
        from_name="RoomKit Demo",
    )
    async with RoomKit() as kit:
        await send_email(kit, config, env["EMAIL_TO"])


async def send_email(kit: RoomKit, config: ElasticEmailConfig, recipient: str) -> None:
    """Broadcast one WebSocket message to the room's email channel."""
    await broadcast_email(
        kit,
        ElasticEmail(config),
        sender=config.from_email,
        recipient=recipient,
        body="This email was sent via Elastic Email!",
    )


if __name__ == "__main__":
    asyncio.run(main())
