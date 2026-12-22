"""Continuous CPU profiling with Pyroscope.

Demonstrates how to use RoomKit's PyroscopeProfiler to profile a voice
application and attribute CPU samples to individual rooms and sessions.

Requirements:
    uv sync --locked --extra pyroscope

Start a local Pyroscope server first:
    docker run -p 4040:4040 grafana/pyroscope

Run with:
    uv run --locked --extra pyroscope python -m infrastructure.telemetry_pyroscope

Environment variables:
    PYROSCOPE_SERVER  Pyroscope server URL (default: http://localhost:4040)

The voice side is fully mocked (backend, VAD, STT, TTS): one simulated
utterance is transcribed. Its hook simulates a batch of audio work on a
worker thread so the profiler can capture samples tagged with the session.
"""

from __future__ import annotations

import asyncio
import os

from roomkit import HookExecution, HookResult, HookTrigger, RoomKit, VoiceChannel
from roomkit.voice import AudioFrame
from roomkit.voice.backends import MockVoiceBackend
from roomkit.voice.pipeline import AudioPipelineConfig, MockVADProvider, VADEvent, VADEventType
from roomkit.voice.stt import MockSTTProvider
from roomkit.voice.tts import MockTTSProvider
from roomkit_providers.telemetry import PyroscopeProfiler

from shared import setup_logging

logger = setup_logging("telemetry_pyroscope")

ROOM_ID = "demo-room"
SERVER = os.environ.get("PYROSCOPE_SERVER", "http://localhost:4040")

# 640 bytes = 20 ms of 16 kHz 16-bit mono PCM
SILENCE_FRAME = AudioFrame(data=b"\x00" * 640, sample_rate=16000)

# ---------------------------------------------------------------------------
# Pyroscope profiler
# ---------------------------------------------------------------------------

profiler = PyroscopeProfiler(
    application_name="roomkit-demo",
    server_address=SERVER,
    tags={"env": "development"},
)

# For Grafana Cloud, use:
# profiler = PyroscopeProfiler(
#     application_name="roomkit-demo",
#     server_address="https://profiles-prod-001.grafana.net",
#     basic_auth_username="<instance-id>",
#     basic_auth_password="<api-token>",
#     tenant_id="<tenant-id>",
# )


def profile_audio(room_id: str, session_id: str) -> None:
    """Simulate scanning five minutes of PCM without blocking the voice loop."""
    with profiler.tag_session(room_id=room_id, session_id=session_id, backend="mock"):
        samples = memoryview(SILENCE_FRAME.data).cast("h")
        # A single mocked frame often finishes between two profiler samples.
        for _ in range(5 * 60 * 50):
            sum(sample * sample for sample in samples)


async def main() -> None:
    profiler.start()

    # ---------------------------------------------------------------------------
    # Framework
    # ---------------------------------------------------------------------------

    kit = RoomKit()

    backend = MockVoiceBackend()
    # One utterance: speech starts, one frame of speech, speech ends.
    vad = MockVADProvider(
        events=[
            VADEvent(type=VADEventType.SPEECH_START, confidence=0.95),
            None,
            VADEvent(
                type=VADEventType.SPEECH_END,
                audio_bytes=b"\x00" * 3200,
                duration_ms=100.0,
            ),
        ]
    )
    stt = MockSTTProvider(transcripts=["hello world"])
    tts = MockTTSProvider()

    voice = VoiceChannel(
        "voice",
        backend=backend,
        stt=stt,
        tts=tts,
        pipeline=AudioPipelineConfig(vad=vad),
    )
    kit.register_channel(voice)

    # ---------------------------------------------------------------------------
    # Hook: profile each transcription with session tags
    # ---------------------------------------------------------------------------

    transcribed = asyncio.Event()

    @kit.hook(HookTrigger.ON_TRANSCRIPTION, execution=HookExecution.ASYNC)
    async def on_transcription(event, ctx) -> HookResult:
        logger.info("[STT] %s", event.text)
        await asyncio.to_thread(profile_audio, event.session.room_id, event.session.id)
        transcribed.set()
        return HookResult.allow()

    # ---------------------------------------------------------------------------
    # Run
    # ---------------------------------------------------------------------------

    try:
        await kit.create_room(room_id=ROOM_ID)
        await kit.attach_channel(ROOM_ID, "voice")

        session = await backend.connect(ROOM_ID, "user-1", "voice")
        await kit.join(ROOM_ID, "voice", session=session)
        logger.info("Session started: %s", session.id)

        # Simulate some audio frames (20 ms each)
        for _ in range(50):
            await backend.simulate_audio_received(session, SILENCE_FRAME)
            await asyncio.sleep(0.02)

        await asyncio.wait_for(transcribed.wait(), timeout=5.0)
        logger.info("Done. Look for roomkit-demo in the Pyroscope UI.")
    finally:
        try:
            await kit.close()
        finally:
            profiler.stop()


if __name__ == "__main__":
    asyncio.run(main())
