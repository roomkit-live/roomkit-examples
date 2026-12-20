"""Route both Buzz examples through RoomKit without joining a community."""

from __future__ import annotations

import asyncio
import secrets
import time
from importlib.util import find_spec
from unittest.mock import AsyncMock
from uuid import uuid4

import pytest

pytestmark = pytest.mark.skipif(
    find_spec("roomkit_providers") is None, reason="requires --extra providers"
)


@pytest.mark.parametrize("agent", [False, True])
async def test_live_threaded_echo(monkeypatch: pytest.MonkeyPatch, agent: bool) -> None:
    from messaging import buzz_agent, buzz_bot
    from roomkit import ProviderResult, RoomKit
    from roomkit_providers.buzz.relay import Buzz, BuzzRelay, parse_buzz_event

    channel = str(uuid4())
    monkeypatch.setenv("BUZZ_RELAY_URL", "ws://127.0.0.1:1")
    monkeypatch.setenv("BUZZ_PRIVATE_KEY", secrets.token_hex(32))
    monkeypatch.setenv("BUZZ_CHANNEL_ID", channel)
    monkeypatch.delenv("BUZZ_AUTH_TAG", raising=False)
    monkeypatch.delenv("BUZZ_EXIT_AFTER_INACTIVITY", raising=False)
    send = AsyncMock(return_value=ProviderResult(success=True))
    react = AsyncMock(return_value=ProviderResult(success=True))
    monkeypatch.setattr(Buzz, "send", send)
    monkeypatch.setattr(Buzz, "send_reaction", react)

    async def attach(
        kit: RoomKit, channel_id: str, source: BuzzRelay, *, auto_restart: bool
    ) -> None:
        assert isinstance(source, BuzzRelay)
        assert source.channel_id == channel_id == "buzz-main"
        assert auto_restart
        now = int(time.time())
        for key, target, timestamp in [
            ("a", channel, 1),
            ("b", str(uuid4()), now),
            ("c", channel, now),
            ("d", channel, now),
        ]:
            tags = [["h", target]]
            if key == "d":
                tags.append(["e", "e" * 64, "", "root"])
            message = parse_buzz_event(
                {
                    "id": key * 64,
                    "pubkey": "f" * 64,
                    "kind": 9,
                    "tags": tags,
                    "content": f"hello {key}",
                    "created_at": timestamp,
                },
                channel_id,
            )
            assert message is not None
            await kit.process_inbound(message)

        if agent:
            assert source.on_owner_command is not None
            await source.on_owner_command("shutdown", {})

    monkeypatch.setattr(RoomKit, "attach_source", attach)
    monkeypatch.setattr(buzz_bot, "run_until_stopped", RoomKit.close)
    # Leave the test runner's signal handlers intact.
    loop = asyncio.get_running_loop()
    monkeypatch.setattr(loop, "add_signal_handler", lambda *args: None)
    monkeypatch.setattr(loop, "remove_signal_handler", lambda *args: True)
    if agent:
        assert await asyncio.wait_for(buzz_agent.main(), timeout=5) == 0
    else:
        await buzz_bot.main()

    assert [
        (call.args[0].content.body, call.args[0].channel_data.thread_id, call.kwargs["to"])
        for call in send.await_args_list
    ] == [("echo: hello c", "c" * 64, channel), ("echo: hello d", "e" * 64, channel)]
    expected = [] if agent else [("c" * 64, "👀"), ("d" * 64, "👀")]
    assert [call.args for call in react.await_args_list] == expected
