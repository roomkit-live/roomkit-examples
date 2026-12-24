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
    pytest.importorskip("roomkit_providers")
    from roomkit_providers.tts import sherpa_onnx as tts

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
    assert requested == ["ten-vad", "qwen3-asr-0.6b-int8"]


@pytest.mark.parametrize("language", ["", "fr-CA"])
def test_qwen_decodes_once_after_vad_with_a_language_hint(monkeypatch, language):
    pytest.importorskip("roomkit_providers.stt.sherpa_onnx")
    from voice.stt import voice_qwen3_asr as demo

    class ChannelReady(Exception):
        pass

    def config(name, **settings):
        assert name == "qwen3-asr-0.6b-int8"
        return demo.SherpaOnnxSTTConfig(mode="qwen3_asr", **settings)

    def check_channel(name, **options):
        assert options["stt_mode"] == "batch"
        assert options["stt"].language == language
        assert options["stt"].provider == "cpu"
        assert options["stt"].num_threads == 3
        assert options["pipeline"].vad is not None
        raise ChannelReady

    monkeypatch.setenv("LLM_MODEL", "test")
    monkeypatch.setenv("ASR_LANGUAGE", language)
    monkeypatch.setenv("ASR_NUM_THREADS", "3")
    monkeypatch.delenv("ONNX_PROVIDER", raising=False)
    monkeypatch.delenv("CONSOLE", raising=False)
    monkeypatch.setattr(demo, "require_local_models", lambda *models: None)
    monkeypatch.setattr(demo, "local_tts", lambda: (object(), 24000))
    monkeypatch.setattr(demo, "LocalAudioBackend", lambda **kwargs: object())
    monkeypatch.setattr(demo.SherpaOnnxVADConfig, "from_local_model", lambda *a, **kw: object())
    monkeypatch.setattr(demo, "SherpaOnnxVADProvider", lambda cfg: object())
    monkeypatch.setattr(demo.SherpaOnnxSTTConfig, "from_local_model", config)
    monkeypatch.setattr(demo, "SherpaOnnxSTTProvider", lambda cfg: cfg)
    monkeypatch.setattr(demo, "VoiceChannel", check_channel)
    with pytest.raises(ChannelReady):
        asyncio.run(demo.main())


def test_phonon_demo_preserves_zero_speed_and_warns_about_threads(monkeypatch):
    phonon = pytest.importorskip("roomkit_providers.tts.phonon")
    from voice.audio import voice_local_phonon as demo

    warnings = []
    monkeypatch.setenv("PHONON_THREADS", "4")
    monkeypatch.setenv("PHONON_SPEED", "0")
    monkeypatch.setenv("PHONON_CATALOG", "local/voices.jsonl")
    monkeypatch.setenv("PHONON_VOICE", "Coralie")
    monkeypatch.setattr(demo.logger, "warning", warnings.append)
    monkeypatch.setattr(demo, "PhononTTSProvider", lambda config: config)
    config = demo.build_tts()
    assert isinstance(config, phonon.PhononTTSConfig)
    assert config.duration_delta == 0
    assert config.voice == "Coralie"
    assert config.catalog == "local/voices.jsonl"
    assert len(warnings) == 1 and "PHONON_THREADS" in warnings[0]


@pytest.mark.parametrize(
    "option", ["REF_AUDIO", "REF_TEXT", "TTS_BACKBONE", "TTS_CODEC", "TTS_DEVICE"]
)
def test_neutts_demo_rejects_legacy_options_before_capture(monkeypatch, option):
    pytest.importorskip("roomkit_providers.tts.neutts")
    from voice.tts.voice_neutts import build_tts

    monkeypatch.setenv(option, "discarded")
    with pytest.raises(SystemExit, match=option) as error:
        build_tts()
    assert "discarded" not in str(error.value)


def test_neutts_demo_loads_mini_settings_without_importing_the_model(monkeypatch):
    import sys

    pytest.importorskip("roomkit_providers.tts.neutts")
    from voice.tts import voice_neutts as demo

    for key in ("REF_AUDIO", "REF_TEXT", "TTS_BACKBONE", "TTS_CODEC", "TTS_DEVICE"):
        monkeypatch.delenv(key, raising=False)
    monkeypatch.setitem(sys.modules, "neutts", None)
    monkeypatch.setenv("NEUTTS_LIBRARY", "runtime")
    monkeypatch.setenv("NEUTTS_MODEL", "model")
    monkeypatch.setenv("NEUTTS_VOICE", "louis")
    monkeypatch.setattr(demo, "NeuTTSProvider", lambda config: config)
    config = demo.build_tts()
    assert (config.language, config.voice) == ("fr", "louis")
    assert (config.library, config.model) == ("runtime", "model")
