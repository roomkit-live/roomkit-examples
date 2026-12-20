"""Teams activities through the native readers and a loopback HTTP endpoint."""

from __future__ import annotations

from importlib.util import find_spec
from unittest.mock import AsyncMock

import pytest

pytestmark = pytest.mark.skipif(
    find_spec("roomkit_providers") is None, reason="requires --extra providers"
)


async def test_offline_echo(capsys: pytest.CaptureFixture[str]) -> None:
    from messaging import teams_echo

    await teams_echo.main()
    output = capsys.readouterr().out
    assert "Mock provider captured 2 outbound message(s)" in output
    assert "Echo: Hello from Teams!" in output
    assert "Echo: tell me a joke" in output
    assert "(no messages parsed" in output


async def test_bot_only_stores_verified_conversations(monkeypatch: pytest.MonkeyPatch) -> None:
    pytest.importorskip("aiohttp")
    from aiohttp.test_utils import TestClient, TestServer
    from messaging import teams_bot
    from roomkit import ProviderResult, RoomKit
    from roomkit_providers.teams.botframework import BotFrameworkTeams, TeamsConfig

    provider = BotFrameworkTeams(TeamsConfig(app_id="bot", app_password="test"))
    kit = RoomKit()
    activity = {
        "type": "message",
        "channelId": "msteams",
        "id": "post",
        "serviceUrl": "https://example.invalid/",
        "from": {"id": "user"},
        "recipient": {"id": "bot", "name": "Bot"},
        "conversation": {"id": "group", "conversationType": "groupChat"},
        "text": "<at>Bot</at> hello",
        "entities": [{"type": "mention", "mentioned": {"id": "bot"}}],
        "replyToId": "parent",
    }
    sent = AsyncMock(return_value=ProviderResult(success=True))
    monkeypatch.setattr(provider, "send", sent)
    try:
        async with TestClient(TestServer(teams_bot.make_app(kit, provider))) as client:
            response = await client.post("/api/messages", json=activity)
            assert response.status == 401
            assert await provider.conversation_store.list_all() == {}
            sent.assert_not_awaited()
            for index in range(50):
                await kit.create_room(room_id=f"other-{index}")

            # Accept just the fixture here. Token verification is tested by the provider.
            monkeypatch.setattr(
                provider, "verify_signature", lambda body, token: token == "fixture"
            )
            response = await client.post(
                "/api/messages", json=activity, headers={"Authorization": "fixture"}
            )
            assert response.status == 200
            assert await provider.conversation_store.get("group") is not None
            sent.assert_awaited_once()
            assert sent.await_args.kwargs["to"] == "group"
            reply = sent.await_args.args[0]
            assert reply.content.body == "Echo: hello"
            assert reply.channel_data.thread_id == "parent"
            followup = dict(activity, id="next", entities=[], text="all done")
            response = await client.post(
                "/api/messages", json=followup, headers={"Authorization": "fixture"}
            )
            assert response.status == 200
            sent.assert_awaited_once()
    finally:
        await kit.close()
