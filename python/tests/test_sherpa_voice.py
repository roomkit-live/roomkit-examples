"""Exercise the local detector setup without a microphone or service credentials."""

import sys
from importlib import import_module
from unittest.mock import AsyncMock, MagicMock

import pytest


@pytest.mark.parametrize("name", ["wake_word", "wake_word_tinyasr"])
async def test_wake_options_are_checked_before_capture(
    monkeypatch: pytest.MonkeyPatch, name: str
) -> None:
    pytest.importorskip("roomkit_providers")
    example = import_module(f"voice.audio.{name}")

    monkeypatch.setattr(example, "require_env", lambda key: {key: ""})
    monkeypatch.setenv("WAKE_PHRASES", "hey nova")
    monkeypatch.setenv("MAX_DISTANCE", "1")
    with pytest.raises(ValueError, match="distance"):
        await example.main()


async def test_each_wake_example_opens_the_same_call(monkeypatch: pytest.MonkeyPatch) -> None:
    pytest.importorskip("roomkit_providers")
    from roomkit_providers.pipeline.wake import (
        SherpaOnnxWakeWordDetector,
        TinyAsrWakeWordDetector,
    )
    from voice.audio import wake_word, wake_word_tinyasr

    monkeypatch.setattr(SherpaOnnxWakeWordDetector, "kroko_fr", lambda *args: "kroko")
    monkeypatch.setattr(TinyAsrWakeWordDetector, "french", lambda *args: "tinyasr")
    monkeypatch.setenv("WAKE_PHRASES", "salut marcel,ok nova")
    for example, detector in ((wake_word, "kroko"), (wake_word_tinyasr, "tinyasr")):
        serve = AsyncMock()
        monkeypatch.setattr(example, "require_env", lambda key: {key: "secret"})
        monkeypatch.setattr(example, "serve_wake_calls", serve)
        await example.main()
        serve.assert_awaited_once_with("secret", ["salut marcel", "ok nova"], detector)


async def test_enrollment_uses_the_speaker_model_and_threshold(
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    pytest.importorskip("roomkit_providers")
    from roomkit_providers.pipeline.diarization import (
        SherpaOnnxDiarizationConfig,
        SherpaOnnxDiarizationProvider,
    )
    from voice.audio import voice_pipeline_speakers as demo

    assert demo.SherpaOnnxDiarizationProvider is SherpaOnnxDiarizationProvider
    monkeypatch.setattr(demo, "require_env", lambda *keys: {"SPEAKER_MODEL": "speaker.onnx"})
    monkeypatch.setenv("MATCH_THRESHOLD", "0.42")
    monkeypatch.setattr(sys, "argv", ["demo", "Alice", "Bob"])
    create = MagicMock(side_effect=FileNotFoundError("missing speaker model"))
    monkeypatch.setattr(demo, "SherpaOnnxDiarizationProvider", create)
    with pytest.raises(FileNotFoundError, match="missing speaker model"):
        await demo.main()
    create.assert_called_once_with(
        SherpaOnnxDiarizationConfig(model="speaker.onnx", search_threshold=0.42)
    )
