"""Choose local synthesis and the sample rate the speaker must play."""

from __future__ import annotations

import logging
import os

from roomkit.voice.tts import TTSProvider

from .models import require_local_models

logger = logging.getLogger(__name__)


def local_tts(onnx_provider: str = "cpu") -> tuple[TTSProvider, int]:
    """Use the cached English Phonon model or an explicit local voice."""
    model = os.environ.get("TTS_MODEL") or "phonon-31m-en"
    voice = os.environ.get("TTS_VOICE") or None
    if model.startswith(("phonon-", "hf://gradium/phonon-")):
        from roomkit_providers.tts.phonon import PhononTTSConfig, PhononTTSProvider

        language = os.environ.get("TTS_LANGUAGE") or ("fr" if model.endswith("-fr") else "en")
        config = PhononTTSConfig(model=model, language=language, voice=voice)
        logger.info("TTS: Gradium Phonon (%s, local CPU, 24 kHz)", model)
        return PhononTTSProvider(config), 24000

    if model.startswith("vits-piper-"):
        raise SystemExit(
            "These Piper exports require the phonemizer removed in Sherpa 2. "
            "Unset TTS_MODEL for Phonon or use TTS_MODEL=kokoro-int8-multi-lang-v1_0."
        )

    from roomkit_providers.tts.sherpa_onnx import SherpaOnnxTTSConfig, SherpaOnnxTTSProvider

    require_local_models(model)
    sherpa = SherpaOnnxTTSConfig.from_local_model(
        model,
        voice=voice or os.environ.get("TTS_SPEAKER_ID") or None,
        speed=float(os.environ.get("TTS_SPEED", "1.0")),
        provider=onnx_provider,
    )
    if os.environ.get("TTS_SAMPLE_RATE"):
        sherpa = SherpaOnnxTTSConfig.model_validate(
            {**sherpa.model_dump(), "sample_rate": int(os.environ["TTS_SAMPLE_RATE"])}
        )
    logger.info("TTS: sherpa-onnx (%s, %d Hz)", model, sherpa.sample_rate)
    return SherpaOnnxTTSProvider(sherpa), sherpa.sample_rate
