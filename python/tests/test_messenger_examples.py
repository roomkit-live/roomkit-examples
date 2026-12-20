"""Exercise Messenger on loopback with the installed native binding."""

from __future__ import annotations

from importlib.util import find_spec

import pytest

pytestmark = pytest.mark.skipif(
    find_spec("roomkit_providers") is None, reason="requires --extra providers"
)


async def test_signed_batch_and_graph_delivery(capsys: pytest.CaptureFixture[str]) -> None:
    from messaging import facebook_messenger as demo

    await demo.main()
    assert capsys.readouterr().out.splitlines() == [
        "Verified from USER_PSID: Hello from Messenger!",
        "Graph received for USER_PSID: Hi! How can I help?",
        "Messenger delivery: sent",
        "Room history: 4 events",
    ]


async def test_changed_body_is_rejected_before_parsing() -> None:
    from messaging import facebook_messenger as demo
    from roomkit import RoomKit
    from roomkit_providers.messenger.facebook import FacebookMessenger, MessengerConfig

    secret = "test-only"
    body, signature = demo.sample_webhook(secret)
    provider = FacebookMessenger(MessengerConfig(page_access_token="demo", app_secret=secret))
    try:
        async with RoomKit() as kit:
            with pytest.raises(PermissionError, match="Invalid Messenger signature"):
                await demo.receive(kit, provider, body + b"!", signature)
    finally:
        await provider.close()
