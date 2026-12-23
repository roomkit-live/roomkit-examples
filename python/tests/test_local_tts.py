"""The local examples must configure playback at the selected voice's rate."""

import asyncio

import pytest

from shared.local_tts import local_tts


def test_phonon_opens_without_an_onnx_voice_or_a_network_request(monkeypatch):
    phonon = pytest.importorskip("roomkit_providers.tts.phonon")
    for key in ("TTS_MODEL", "TTS_VOICE", "TTS_LANGUAGE"):
        monkeypatch.delenv(key, raising=False)
    tts, rate = local_tts("cuda")
    try:
        assert isinstance(tts, phonon.PhononTTSProvider)
        assert rate == 24000
    finally:
        asyncio.run(tts.close())


def test_piper_explains_the_missing_frontend_before_capture(monkeypatch):
    monkeypatch.setenv("TTS_MODEL", "vits-piper-en_US-amy-low")
    with pytest.raises(SystemExit, match="Unset TTS_MODEL"):
        local_tts()


def test_sherpa_override_uses_the_voice_rate_and_options(monkeypatch):
    from roomkit.voice import tts

    monkeypatch.setenv("TTS_MODEL", "kokoro-int8-multi-lang-v1_0")
    monkeypatch.setenv("TTS_SPEAKER_ID", "3")
    monkeypatch.delenv("TTS_VOICE", raising=False)
    monkeypatch.setenv("TTS_SAMPLE_RATE", "22050")
    monkeypatch.setenv("TTS_SPEED", "1.1")
    monkeypatch.setattr("shared.local_tts.require_local_models", lambda name: None)
    seen = {}

    def load(model, **options):
        seen.update(model=model, **options)
        return tts.SherpaOnnxTTSConfig(sample_rate=24000)

    monkeypatch.setattr(tts.SherpaOnnxTTSConfig, "from_local_model", staticmethod(load))
    monkeypatch.setattr(tts, "SherpaOnnxTTSProvider", lambda config: config)
    config, rate = local_tts("cuda")
    assert rate == config.sample_rate == 22050
    assert seen == {
        "model": "kokoro-int8-multi-lang-v1_0",
        "voice": "3",
        "speed": 1.1,
        "provider": "cuda",
    }


def test_qwen_asr_uses_the_voice_rate_for_playback_only(monkeypatch):
    phonon = pytest.importorskip("roomkit_providers.tts.phonon")
    from voice.stt import voice_qwen3_asr as demo

    class BackendReady(Exception):
        pass

    def check_backend(**options):
        assert options["input_sample_rate"] == 16000
        assert options["output_sample_rate"] == 24000
        raise BackendReady

    requested = []
    monkeypatch.setenv("LLM_MODEL", "test")
    monkeypatch.delenv("CONSOLE", raising=False)
    monkeypatch.setattr(demo, "require_local_models", lambda *models: requested.extend(models))
    monkeypatch.delenv("TTS_MODEL", raising=False)
    monkeypatch.setattr(phonon, "PhononTTSProvider", lambda config: object())
    monkeypatch.setattr(demo, "LocalAudioBackend", check_backend)
    with pytest.raises(BackendReady):
        asyncio.run(demo.main())
    assert requested == ["ten-vad"]
