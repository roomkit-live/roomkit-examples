"""Check the two-track clock without a device, native bindings or a receiver."""

from __future__ import annotations

from unittest.mock import AsyncMock, Mock

import pytest
from realtime.providers import audio_telemetry as demo


def test_portable_signals(monkeypatch: pytest.MonkeyPatch) -> None:
    monkeypatch.setattr(demo.sys, "platform", "linux")
    caller, agent = demo.signals()
    assert caller != agent
    assert len(caller) == len(agent) == 3 * demo.RATE * 2


async def test_overlap_pause_and_silence(monkeypatch: pytest.MonkeyPatch) -> None:
    caller, agent = Mock(), Mock()
    block = demo.BLOCK_BYTES
    left, right = b"\x01" * (100 * block), b"\x02" * (100 * block)
    monkeypatch.setattr(demo, "signals", lambda: (left, right))
    sleep = AsyncMock()
    monkeypatch.setattr(demo.asyncio, "sleep", sleep)
    await demo.simulate(caller, agent)

    def blocks(track: Mock) -> list[bytes]:
        calls = track.push_pcm.call_args_list
        assert all(rate == demo.RATE and len(data) == block for (data, rate), _ in calls)
        return [args[0] for args, _ in calls]

    silent = bytes(block)
    a, b = blocks(caller), blocks(agent)
    assert len(a) == len(b) == sleep.await_count == 500
    assert a[0] == left[:block] and b[0] == silent
    assert a[60] == left[:block] and b[60] == right[:block]
    assert a[120] == silent and b[120] == right[:block]
    assert a[320] == b[320] == silent
    assert a[360] == silent and b[360] == right[:block]
    assert a[-1] == b[-1] == silent


async def test_stops_when_a_track_rejects_audio(monkeypatch: pytest.MonkeyPatch) -> None:
    caller, agent = Mock(), Mock()
    agent.push_pcm.return_value = False
    monkeypatch.setattr(demo, "signals", lambda: (bytes(5000), bytes(5000)))
    await demo.simulate(caller, agent)
    assert caller.push_pcm.call_count == agent.push_pcm.call_count == 1


def test_receiver_preview_sends_network_byte_order() -> None:
    assert demo.l16(b"\x01\x02\xff\x7f\x00\x80") == b"\x02\x01\x7f\xff\x80\x00"
