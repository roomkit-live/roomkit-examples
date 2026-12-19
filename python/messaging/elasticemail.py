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

from roomkit import EmailChannel, InboundMessage, RoomKit, TextContent, WebSocketChannel
from roomkit_providers.email.elasticemail import ElasticEmail, ElasticEmailConfig

from shared import require_env


async def main() -> None:
    # --- Configuration -------------------------------------------------------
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
    ws = WebSocketChannel("ws-system")
    email_ch = EmailChannel(
        "email-main",
        provider=ElasticEmail(config),
        from_address=config.from_email,
    )
    kit.register_channel(ws)
    kit.register_channel(email_ch)

    await kit.create_room(room_id="demo-room")
    await kit.attach_channel("demo-room", "ws-system")
    await kit.attach_channel(
        "demo-room",
        "email-main",
        metadata={
            "email_address": recipient,
            "subject": "Hello from RoomKit",
        },
    )

    # --- Send a message ------------------------------------------------------
    # The message enters from ws-system and gets broadcast to email-main,
    # which triggers ElasticEmail.send().
    result = await kit.process_inbound(
        InboundMessage(
            channel_id="ws-system",
            sender_id="system",
            content=TextContent(body="This email was sent via Elastic Email!"),
        ),
        room_id="demo-room",
    )
    # process_inbound waits for the delivery set: the email channel's outcome
    # is in delivery_results (a provider failure is logged, not raised).
    email = result.delivery_results.get("email-main")
    if email is None or email.status == "failed":
        reason = email.error.message if email and email.error else "not delivered"
        print(f"Email to {recipient} FAILED: {reason}")
    else:
        print(f"Email to {recipient} {email.status} (id={email.provider_message_id})")

    # --- Show conversation history -------------------------------------------
    events = await kit.store.list_events("demo-room")
    print(f"\nRoom history ({len(events)} events):")
    for ev in events:
        print(f"  [{ev.source.channel_id}] {ev.content.body}")  # type: ignore[union-attr]

    if email is None or email.status == "failed":
        raise SystemExit(1)
    print("\nDone.")


if __name__ == "__main__":
    asyncio.run(main())
