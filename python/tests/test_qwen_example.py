"""Drive Qwen Live's documented wire through the provider, without a service."""

from __future__ import annotations

import asyncio
import json
import logging
import runpy
import signal
import sys
from collections.abc import Iterator
from functools import partial
from threading import Thread
from typing import Any
from unittest.mock import AsyncMock, MagicMock

import pytest
from roomkit import RoomKit
from websockets.sync.server import ServerConnection, serve

from tests.fake_audio_devices import FakeMic, FakeSpeaker

pytest.importorskip("roomkit_providers")

_BLOCK = 960


def _mock_sounddevice() -> MagicMock:
    """Create a mock sounddevice module."""
    sd = MagicMock()
    sd.RawInputStream = FakeMic
    sd.RawOutputStream = FakeSpeaker
    sd.CallbackStop = type("CallbackStop", (Exception,), {})
    sd.play = MagicMock()
    sd.wait = MagicMock()
    sd.stop = MagicMock()
    return sd


def _drain_block(backend) -> bytes:
    """Play one 20 ms block at once, as if nothing waited in PortAudio's buffer."""
    speaker = backend._speaker
    played = speaker._take(_BLOCK // 2)
    speaker._report(speaker._ends)
    return played


class Socket:
    def __init__(self) -> None:
        self.connection: ServerConnection
        self.sent: list[dict[str, Any]] = []

        self.rejection: dict[str, Any] | None = None

    def push(self, kind: str, **fields: Any) -> None:
        self.connection.send(json.dumps({"type": kind, **fields}))

    def handle(self, connection: ServerConnection) -> None:
        self.connection = connection
        for data in connection:
            self.send(data)

    def send(self, data: str | bytes) -> None:
        event = json.loads(data)
        self.sent.append(event)
        if event["type"] == "session.update":
            self.push("session.created", session={"id": "socket"})
            if self.rejection is not None:
                self.connection.send(json.dumps(self.rejection))
            else:
                self.push("session.updated", session=event["session"])
        if event["type"] == "session.close":
            self.push("session.closed", usage={"seconds": 7})


@pytest.fixture
def socket(monkeypatch: pytest.MonkeyPatch) -> Iterator[Socket]:
    # The native WebSocket runs outside asyncio, including for the synchronous CLI.
    from roomkit_providers.realtime import qwen

    ws = Socket()
    with serve(ws.handle, "127.0.0.1", 0) as server:
        worker = Thread(target=server.serve_forever, daemon=True)
        worker.start()
        url = f"ws://127.0.0.1:{server.socket.getsockname()[1]}/live"
        config = partial(qwen.QwenLiveConfig, base_url=url)
        monkeypatch.setattr(qwen, "QwenLiveConfig", config)
        if demo := sys.modules.get("realtime.realtime_voice_local_qwen"):
            monkeypatch.setattr(demo, "QwenLiveConfig", config)
        try:
            yield ws
        finally:
            server.shutdown()
            worker.join(timeout=3)


_TTS_REFUSAL = {
    "type": "error",
    "error": {
        "type": "server_error",
        "code": "PROTOCOL_ERROR",
        "message": "TTS session.config failed: {'error': {'message': 'CUDA out of memory. "
        "Tried to allocate 48.00 MiB. GPU 0 has a total capacity of 71.12 GiB'}}",
        "details": {"upstream_code": "409", "request_id": "sess_example", "retryable": False},
    },
}


def test_microphone_cli_reports_cloud_refusal_once(
    socket: Socket, monkeypatch: pytest.MonkeyPatch, caplog: pytest.LogCaptureFixture
) -> None:
    from roomkit.voice.realtime import MockRealtimeTransport
    from roomkit_providers import local_audio

    transport = MockRealtimeTransport()
    monkeypatch.setattr(local_audio, "LocalAudioBackend", lambda **kw: transport)
    monkeypatch.setattr(
        "shared.run_until_stopped",
        AsyncMock(side_effect=AssertionError("Refused session started")),
    )
    monkeypatch.setenv("DASHSCOPE_API_KEY", "test")
    monkeypatch.setenv("AEC", "0")
    socket.rejection = _TTS_REFUSAL
    caplog.set_level(logging.INFO)
    with pytest.raises(SystemExit) as stopped:
        runpy.run_module("realtime.realtime_voice_local_qwen", run_name="__main__")
    # A SystemExit message is printed once on stderr and exits with status 1.
    assert str(stopped.value.code).count("sess_example") == 1
    assert "sess_example" not in caplog.text
    assert not [r for r in caplog.records if r.levelno >= logging.ERROR or r.exc_info]
    assert [c.method for c in transport.calls].count("disconnect") == 1
    assert [p["type"] for p in socket.sent] == ["session.update"]


async def test_microphone_example_stores_the_final_transcript_on_stop(
    socket: Socket, monkeypatch: pytest.MonkeyPatch
) -> None:
    from realtime import realtime_voice_local_qwen as demo
    from roomkit import TextContent
    from roomkit.store import InMemoryStore
    from roomkit.voice.realtime import MockRealtimeTransport

    store = InMemoryStore()
    kit = RoomKit(store=store)
    monkeypatch.setattr(demo, "RoomKit", lambda: kit)
    monkeypatch.setattr(demo, "LocalAudioBackend", lambda **kwargs: MockRealtimeTransport())
    monkeypatch.setenv("DASHSCOPE_API_KEY", "test")
    monkeypatch.setenv("AEC", "0")
    # Stop through the demo's normal signal handler without sending SIGINT to pytest.
    monkeypatch.setattr(
        asyncio.get_running_loop(),
        "add_signal_handler",
        lambda sig, cb: cb() if sig == signal.SIGINT else None,
    )
    send = socket.send

    def send_with_final_words(data: str | bytes) -> None:
        if json.loads(data)["type"] == "session.close":
            socket.push("session.input_transcript.delta", delta="Goodbye.")
        send(data)

    monkeypatch.setattr(socket, "send", send_with_final_words)
    await demo.main()
    events = await store.list_events("qwen-demo")
    assert [e.content.body for e in events if isinstance(e.content, TextContent)] == ["Goodbye."]


@pytest.mark.parametrize("with_aec", [True, False])
async def test_microphone_example_plays_across_a_late_qwen_packet(
    monkeypatch: pytest.MonkeyPatch,
    with_aec: bool,
) -> None:
    from realtime import realtime_voice_local_qwen as demo
    from roomkit.voice.pipeline import MockAECProvider

    aec = MockAECProvider()
    if with_aec:
        monkeypatch.delenv("AEC", raising=False)
        monkeypatch.setattr(demo, "build_aec", lambda *args: aec)
    else:
        monkeypatch.setenv("AEC", "0")
    monkeypatch.setitem(sys.modules, "sounddevice", _mock_sounddevice())
    transport = demo.build_transport()
    session = await transport.connect("room", "user", "qwen")
    try:
        await transport.accept(session, None)
        # 160 ms of PCM per packet. The second packet is 60 ms late.
        packet = b"\x01\x01" * 3840
        rendered = []
        for tick in range(28):
            if tick in (0, 11):
                await transport.send_audio(session, packet)
            if tick == 11:
                transport.end_of_response(session)
            rendered.append(_drain_block(transport))
        played = b"".join(rendered).strip(b"\x00")
        assert played == packet * 2
        assert transport.rt_underruns == 0
        if with_aec:
            assert {f.sample_rate for f in aec.reference_frames} == {16000}
            assert any(any(f.data) for f in aec.reference_frames)
    finally:
        await transport.close()


def test_microphone_example_requires_headphones_when_aec_is_unavailable(
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    from realtime import realtime_voice_local_qwen as demo

    monkeypatch.delenv("AEC", raising=False)
    monkeypatch.setattr(demo, "build_aec", lambda *args: None)
    with pytest.raises(SystemExit, match="headphones with AEC=0"):
        demo.build_transport()
