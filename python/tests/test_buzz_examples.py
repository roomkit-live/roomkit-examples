"""Route both Buzz examples through RoomKit without joining a community."""

from __future__ import annotations

import asyncio
import logging
import secrets
import time
from importlib.util import find_spec
from unittest.mock import AsyncMock
from uuid import uuid4

import pytest

pytestmark = pytest.mark.skipif(
    find_spec("roomkit_providers") is None, reason="requires --extra providers"
)


@pytest.mark.parametrize(("agent", "fail_first"), [(False, False), (False, True), (True, False)])
async def test_live_threaded_echo(
    monkeypatch: pytest.MonkeyPatch, caplog: pytest.LogCaptureFixture, agent: bool, fail_first: bool
) -> None:
    from messaging import buzz_agent, buzz_bot
    from roomkit import ProviderResult, RoomKit
    from roomkit.providers.ai import ProviderError
    from roomkit_providers.buzz.relay import Buzz, BuzzRelay, parse_buzz_event

    bridge_logger = logging.getLogger("roomkit.providers.buzz")
    caplog.set_level(logging.WARNING, logger=bridge_logger.name)
    channel = str(uuid4())
    monkeypatch.setenv("BUZZ_RELAY_URL", "ws://127.0.0.1:1")
    monkeypatch.setenv("BUZZ_PRIVATE_KEY", secrets.token_hex(32))
    monkeypatch.setenv("BUZZ_CHANNEL_ID", channel)
    monkeypatch.delenv("BUZZ_AUTH_TAG", raising=False)
    monkeypatch.delenv("BUZZ_EXIT_AFTER_INACTIVITY", raising=False)
    send = AsyncMock(return_value=ProviderResult(success=True))
    react = AsyncMock(return_value=ProviderResult(success=True))
    if fail_first:
        react.side_effect = [ValueError("private reaction data"), react.return_value]
        send.side_effect = [ProviderError("private delivery data"), send.return_value]
    monkeypatch.setattr(Buzz, "send", send)
    monkeypatch.setattr(Buzz, "send_reaction", react)

    async def attach(
        kit: RoomKit, channel_id: str, source: BuzzRelay, *, auto_restart: bool
    ) -> None:
        assert isinstance(source, BuzzRelay)
        assert source.channel_id == channel_id == "buzz-main"
        assert auto_restart
        bridge_logger.warning("private bridge response")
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

    assert bridge_logger.level == logging.WARNING
    assert "private bridge response" not in caplog.text
    assert [
        (call.args[0].content.body, call.args[0].channel_data.thread_id, call.kwargs["to"])
        for call in send.await_args_list
    ] == [("echo: hello c", "c" * 64, channel), ("echo: hello d", "e" * 64, channel)]
    expected = [] if agent else [("c" * 64, "👀"), ("d" * 64, "👀")]
    assert [call.args for call in react.await_args_list] == expected
    if fail_first:
        assert "Buzz reaction failed" in caplog.text
        assert "Buzz echo failed" in caplog.text
        assert "private reaction data" not in caplog.text
        assert "private delivery data" not in caplog.text
