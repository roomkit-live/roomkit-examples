"""The sample must complete the bot join before displaying access links."""

import io
from pathlib import Path

import pytest
from roomkit.conference import MockConferenceBackend


async def test_immediate_eof_releases_a_connected_bot(
    monkeypatch: pytest.MonkeyPatch, capsys: pytest.CaptureFixture[str], tmp_path: Path
) -> None:
    pytest.importorskip("roomkit_providers.conference")
    from conferencing import conference_livekit as demo

    for name in ("DEEPGRAM_API_KEY", "ELEVENLABS_API_KEY", "ANTHROPIC_API_KEY", "ROOMKIT_REALTIME"):
        monkeypatch.delenv(name, raising=False)
    monkeypatch.setenv("VAD_MODEL", str(tmp_path / "absent.onnx"))
    monkeypatch.setattr(demo, "RESUME", False)
    monkeypatch.setattr(demo.sys, "stdin", io.StringIO(""))
    backend = MockConferenceBackend()
    monkeypatch.setattr(demo, "LiveKitConferenceBackend", lambda config: backend)

    await demo.main()

    out = capsys.readouterr().out
    assert out.index("bot joined") < out.index("https://meet.livekit.io/custom")
    assert out.count("https://meet.livekit.io/custom") == 2
    calls = [call.method for call in backend.calls]
    assert calls.count("join_as_bot") == calls.count("leave") == 1
    assert not backend.bots
