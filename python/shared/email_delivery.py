"""Broadcast a WebSocket message through a RoomKit email channel."""

from __future__ import annotations

from roomkit import EmailChannel, InboundMessage, RoomKit, TextContent, WebSocketChannel
from roomkit.providers.email import EmailProvider


async def broadcast_email(
    kit: RoomKit, provider: EmailProvider, *, sender: str, recipient: str, body: str
) -> None:
    """Send one email, display room history and exit with failure on refusal."""
    ws = WebSocketChannel("ws-system")
    email_ch = EmailChannel(
        "email-main",
        provider=provider,
        from_address=sender,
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
    # The room forwards the WebSocket message to the attached email channel.
    result = await kit.process_inbound(
        InboundMessage(
            channel_id="ws-system",
            sender_id="system",
            content=TextContent(body=body),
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
