"""SendGrid example — send an email through SendGrid.

This sends one real email. EMAIL_FROM must be a sender address verified in
your SendGrid account.

Run with:
    SENDGRID_API_KEY=... EMAIL_FROM=you@yourdomain.com EMAIL_TO=friend@example.com \
        uv run --locked --extra providers python -m messaging.sendgrid

Environment variables:
    SENDGRID_API_KEY       SendGrid API key (required)
    EMAIL_FROM             verified sender address (required)
    EMAIL_TO               recipient address (required)

Exits non-zero when SendGrid refuses the send.
"""

from __future__ import annotations

import asyncio

from roomkit import RoomKit
from roomkit_providers.email.sendgrid import SendGrid, SendGridConfig

from shared import require_env
from shared.email_delivery import broadcast_email


async def main() -> None:
    env = require_env("SENDGRID_API_KEY", "EMAIL_FROM", "EMAIL_TO")

    config = SendGridConfig(
        api_key=env["SENDGRID_API_KEY"],
        from_email=env["EMAIL_FROM"],
        from_name="RoomKit Demo",
    )
    async with RoomKit() as kit:
        await send_email(kit, config, env["EMAIL_TO"])


async def send_email(kit: RoomKit, config: SendGridConfig, recipient: str) -> None:
    """Broadcast one WebSocket message to the room's email channel."""
    await broadcast_email(
        kit,
        SendGrid(config),
        sender=config.from_email,
        recipient=recipient,
        body="This email was sent via SendGrid!",
    )


if __name__ == "__main__":
    asyncio.run(main())
