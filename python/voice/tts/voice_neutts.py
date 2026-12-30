"""RoomKit -- Local French assistant with NeuTTS Mini 1.

Use the microphone, TEN-VAD, Kroko French, an OpenAI-compatible server and
NeuTTS Mini 1. Prepare the model and voices before starting capture.

Requirements:
    pip install "roomkit-providers[local-audio,sherpa-pipeline,neutts]>=0.31.0"
    python -m roomkit_providers.local_models download zipformer-fr-kroko-2025-08-06 ten-vad

    Accept the terms at https://huggingface.co/neuphonic/neutts-mini-1,
    then download the pinned model with an authorized account:
    hf download neuphonic/neutts-mini-1 --exclude "japanese/*" --revision 0d00c58515ae2063ef41a9781a64005a0bab6ed0

Run (from roomkit-examples/python/):
    LLM_MODEL=qwen3:8b NEUTTS_VOICE=camille \
    uv run --locked --extra local-audio --extra vllm --extra sherpa-onnx --extra neutts python -m voice.tts.voice_neutts

Environment variables:
    NEUTTS_LIBRARY      Optional installed package directory or shared library path
    NEUTTS_MODEL        Local Mini model directory (defaults to the pinned cache)
    NEUTTS_VOICE        French voice name (camille, chloe or louis)
    NEUTTS_VOICES       Optional directory with .mtv files and voices.json

    --- LLM ---
    LLM_MODEL           (required) Model name (e.g. qwen3:8b)
    LLM_BASE_URL        Server endpoint (default: http://localhost:11434/v1)
    LLM_API_KEY         API key if needed (default: none)
    LLM_MAX_TOKENS      Max response tokens (default: 256)
    SYSTEM_PROMPT       Custom system prompt

    --- VAD (sherpa-onnx TEN-VAD) ---
    VAD_THRESHOLD       Speech probability threshold 0-1 (default: 0.35)

    --- Other ---
    CONSOLE             1 shows the RoomKit console dashboard (default: 0)

Press Ctrl+C to stop.
"""

from __future__ import annotations

import asyncio
import os
from importlib.util import find_spec

from roomkit import (
    AIChannel,
    ChannelCategory,
    HookExecution,
    HookResult,
    HookTrigger,
    RoomKit,
    VoiceChannel,
)
from roomkit.voice.pipeline import AudioPipelineConfig
from roomkit_providers.local_audio import LocalAudioBackend
from roomkit_providers.llm.vllm import VLLM, VLLMConfig
from roomkit_providers.pipeline.vad import SherpaOnnxVADConfig, SherpaOnnxVADProvider
from roomkit_providers.stt.sherpa_onnx import SherpaOnnxSTTConfig, SherpaOnnxSTTProvider
from roomkit_providers.tts.neutts import NeuTTSConfig, NeuTTSProvider

from shared import (
    require_env,
    require_local_models,
    setup_console,
    setup_logging,
    wait_for_stop,
)
from shared.chat import ChatClients, with_chat_clients

logger = setup_logging("voice_neutts")


def build_tts() -> NeuTTSProvider:
    """Validate local settings before creating the microphone backend."""
    legacy = ("REF_AUDIO", "REF_TEXT", "TTS_BACKBONE", "TTS_CODEC", "TTS_DEVICE")
    if obsolete := [key for key in legacy if key in os.environ]:
        raise SystemExit(
            "NeuTTS Mini cannot use Nano/Air settings. Unset "
            + ", ".join(obsolete)
            + " and select NEUTTS_VOICE or a directory of Mini voices with NEUTTS_VOICES."
        )
    library = os.environ.get("NEUTTS_LIBRARY")
    if not library:
        spec = find_spec("neutts")
        if spec is None or not spec.submodule_search_locations:
            raise SystemExit("Install roomkit-providers[neutts] or set NEUTTS_LIBRARY.")
        library = spec.submodule_search_locations[0]
    return NeuTTSProvider(
        NeuTTSConfig(
            library=library,
            language="fr",
            voice=os.environ.get("NEUTTS_VOICE") or None,
            voices=os.environ.get("NEUTTS_VOICES") or None,
            model=os.environ.get("NEUTTS_MODEL") or None,
        )
    )


@with_chat_clients
async def main(clients: ChatClients) -> None:
    require_local_models("zipformer-fr-kroko-2025-08-06", "ten-vad")
    env = require_env("LLM_MODEL")
    tts = build_tts()

    kit = RoomKit()
    clients.close_kit_first(kit)
    console_cleanup = setup_console(kit)

    sample_rate = 16000
    # NeuTTS outputs at 24kHz natively
    tts_sample_rate = 24000

    # --- Backend: local mic + speakers ----------------------------------------
    backend = LocalAudioBackend(
        input_sample_rate=sample_rate,
        output_sample_rate=tts_sample_rate,
        channels=1,
        block_duration_ms=20,
    )

    # --- VAD (sherpa-onnx neural VAD) -----------------------------------------
    vad_threshold = float(os.environ.get("VAD_THRESHOLD", "0.35"))
    vad = SherpaOnnxVADProvider(
        SherpaOnnxVADConfig.from_local_model(
            "ten-vad",
            threshold=vad_threshold,
            silence_threshold_ms=600,
            min_speech_duration_ms=200,
            sample_rate=sample_rate,
            provider="cpu",
        )
    )
    logger.info("VAD: sherpa-onnx TEN-VAD (threshold=%.2f)", vad_threshold)

    pipeline_config = AudioPipelineConfig(vad=vad)

    # --- STT (sherpa-onnx) ----------------------------------------------------
    stt = SherpaOnnxSTTProvider(
        SherpaOnnxSTTConfig.from_local_model(
            "zipformer-fr-kroko-2025-08-06",
            sample_rate=sample_rate,
            provider="cpu",
            # Kroko French drops the last word below ~1.5 s of tail silence;
            # the padding costs compute, not waiting time.
            tail_padding_s=1.5,
        )
    )
    logger.info("STT: sherpa-onnx Kroko French")

    # --- LLM (local via OpenAI-compatible API) --------------------------------
    llm_model = env["LLM_MODEL"]
    llm_base_url = os.environ.get("LLM_BASE_URL", "http://localhost:11434/v1")
    ai_provider = clients.own(
        VLLM(
            VLLMConfig(
                model=llm_model,
                base_url=llm_base_url,
                api_key=os.environ.get("LLM_API_KEY", "none"),
                max_tokens=int(os.environ.get("LLM_MAX_TOKENS", "256")),
            )
        )
    )
    logger.info("LLM: %s (base_url=%s)", llm_model, llm_base_url)

    system_prompt = os.environ.get(
        "SYSTEM_PROMPT",
        "Tu es un assistant vocal sympathique. Réponds de manière concise "
        "en une ou deux phrases maximum. Réponds directement sans réflexion "
        "ni monologue interne. /no_think",
    )

    # --- Channels -------------------------------------------------------------
    voice = VoiceChannel(
        "voice",
        stt=stt,
        tts=tts,
        backend=backend,
        pipeline=pipeline_config,
    )
    kit.register_channel(voice)

    ai = AIChannel("ai", provider=ai_provider, system_prompt=system_prompt)
    kit.register_channel(ai)

    # --- Room -----------------------------------------------------------------
    await kit.create_room(room_id="neutts-voice")
    await kit.attach_channel("neutts-voice", "ai", category=ChannelCategory.INTELLIGENCE)

    # --- Hooks ----------------------------------------------------------------
    @kit.hook(HookTrigger.ON_SPEECH_START, execution=HookExecution.ASYNC)
    async def on_speech_start(session, ctx):
        logger.info("Speech started")

    @kit.hook(HookTrigger.ON_SPEECH_END, execution=HookExecution.ASYNC)
    async def on_speech_end(session, ctx):
        logger.info("Speech ended")

    @kit.hook(HookTrigger.ON_TRANSCRIPTION)
    async def on_transcription(event, ctx):
        logger.info("You said: %s", event.text)
        return HookResult.allow()

    @kit.hook(HookTrigger.BEFORE_TTS)
    async def before_tts(text, ctx):
        logger.info("Assistant: %s", text)
        return HookResult.allow()

    # --- Warmup: pre-load models ----------------------------------------------
    logger.info("Loading cached models...")
    await asyncio.gather(stt.warmup(), tts.warmup())
    logger.info("Models loaded — ready!")

    # --- Attach voice channel (auto-starts session) ---------------------------
    await kit.attach_channel("neutts-voice", "voice")

    logger.info("")
    logger.info("NeuTTS Mini ready for French speech")
    logger.info("Speak into your microphone. Press Ctrl+C to stop.")
    logger.info("")

    # --- Keep running until Ctrl+C --------------------------------------------
    await wait_for_stop(cleanup=console_cleanup)


if __name__ == "__main__":
    asyncio.run(main())
