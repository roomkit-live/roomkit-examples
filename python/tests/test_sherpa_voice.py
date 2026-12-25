"""Exercise the local detector setup without a microphone or service credentials."""

import sys
from unittest.mock import MagicMock

import pytest


async def test_wake_options_are_checked_before_capture(monkeypatch: pytest.MonkeyPatch) -> None:
    pytest.importorskip("roomkit_providers")
    from roomkit_providers.pipeline.wake import SherpaOnnxWakeWordDetector
    from voice.audio import wake_word

    assert wake_word.SherpaOnnxWakeWordDetector is SherpaOnnxWakeWordDetector
    monkeypatch.setattr(wake_word, "require_env", lambda key: {key: ""})
    monkeypatch.setenv("WAKE_PHRASES", "hey nova")
    monkeypatch.setenv("MAX_DISTANCE", "1")
    with pytest.raises(ValueError, match="distance"):
        await wake_word.main()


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
