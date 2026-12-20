"""Check both examples without credentials, network calls or audio devices."""

from __future__ import annotations

import asyncio
import json
import subprocess
import sys
from unittest.mock import Mock

import pytest
from roomkit.voice.realtime import MockRealtimeProvider, MockRealtimeTransport

pytest.importorskip("roomkit_providers.realtime.bedrock")

from models.providers import ergo_chat
from realtime.providers import nova_sonic


@pytest.mark.parametrize(
    ("vercel", "key", "model"),
    [
        (False, "AWS_BEARER_TOKEN_BEDROCK", "us.amazon.ergo-1.0"),
        (True, "AI_GATEWAY_API_KEY", "amazon/ergo-1.0"),
    ],
)
async def test_ergo_uses_only_the_chosen_route(monkeypatch, vercel, key, model):
    monkeypatch.delenv("AI_GATEWAY_API_KEY", raising=False)
    monkeypatch.delenv("AWS_BEARER_TOKEN_BEDROCK", raising=False)
    monkeypatch.setenv(key, "offline-test-key")
    provider = ergo_chat.provider_for(vercel=vercel, region="us-east-2")
    try:
        assert provider.model_name == model
        assert provider.name == ("vercel" if vercel else "bedrock")
    finally:
        await provider.close()


def test_sonic_profile_includes_the_temporary_token(monkeypatch, capsys):
    payload = {"AccessKeyId": "test", "SecretAccessKey": "fake-key", "SessionToken": "fake-token"}
    command = Mock(return_value=subprocess.CompletedProcess([], 0, stdout=json.dumps(payload)))
    monkeypatch.setattr(subprocess, "run", command)
    config = nova_sonic.sonic_config("us-east-1", "roomkit")
    assert config.session_token.get_secret_value() == "fake-token"
    assert config.model_dump() == {"region": "us-east-1"}
    assert command.call_args.kwargs["capture_output"]
    assert "roomkit" in command.call_args.args[0]
    assert capsys.readouterr().out == ""


async def test_sonic_room_routes_audio_and_a_tool_call(monkeypatch, capsys):
    provider = MockRealtimeProvider()
    headset = MockRealtimeTransport()
    monkeypatch.setenv("AWS_ACCESS_KEY_ID", "test")
    monkeypatch.setenv("AWS_SECRET_ACCESS_KEY", "fake-key")
    monkeypatch.setattr(sys, "argv", ["nova_sonic"])
    monkeypatch.setattr(nova_sonic, "NovaSonicProvider", lambda config: provider)
    monkeypatch.setattr(nova_sonic, "LocalAudioBackend", lambda **options: headset)

    channel = nova_sonic.RealtimeVoiceChannel
    start = channel.start_session
    ready = asyncio.get_running_loop().create_future()

    async def start_session(self, *args, **kwargs):
        session = await start(self, *args, **kwargs)
        ready.set_result(session)
        return session

    monkeypatch.setattr(channel, "start_session", start_session)
    call = asyncio.create_task(nova_sonic.main())
    try:
        async with asyncio.timeout(5):
            session = await ready
            options = next(c.args for c in provider.calls if c.method == "connect")
            assert options["voice"] == "ambre"
            assert (options["input_sample_rate"], options["output_sample_rate"]) == (16000, 24000)
            await headset.simulate_client_audio(session, b"\x01\x00" * 320)
            while not provider.sent_audio:
                await asyncio.sleep(0.01)
            assert provider.sent_audio == [(session.id, b"\x01\x00" * 320)]
            await provider.simulate_tool_call(session, "c1", "box_colour", {"number": 7})
            while not provider.tool_results:
                await asyncio.sleep(0.01)
            assert provider.tool_results == [(session.id, "c1", "turquoise")]
            await provider.simulate_transcription(session, "turquoise")
            await provider.simulate_audio(session, b"\x02\x00" * 480)
            while not headset.sent_audio:
                await asyncio.sleep(0.01)
            assert headset.sent_audio == [(session.id, b"\x02\x00" * 480)]
            assert "assistant  turquoise" in capsys.readouterr().out
    finally:
        call.cancel()
        with pytest.raises(asyncio.CancelledError):
            await call
    assert any(c.method == "disconnect" for c in provider.calls)
