"""The call a wake phrase opens, for the examples that differ in what hears the phrase."""

from __future__ import annotations

import asyncio
import logging
import os
from collections.abc import Sequence

from roomkit import RealtimeVoiceChannel, RoomKit
from roomkit.voice import SessionEnding, WakeWordDetector, WakeWordListener
from roomkit_providers.local_audio import LocalAudioBackend, LocalMicSource
from roomkit_providers.realtime.gemini import GeminiLiveConfig, GeminiLiveProvider

from shared.lifecycle import run_until_stopped

logger = logging.getLogger(__name__)

ROOM = "wake-word-demo"
SAMPLE_RATE = 24000  # Gemini speaks at 24 kHz; one rate for the whole chain

HANG_UP = {
    "name": "hang_up",
    "description": "End the call. Use it when the user says goodbye or needs nothing more.",
    "parameters": {"type": "object", "properties": {}},
}


async def serve_wake_calls(
    api_key: str, phrases: Sequence[str], detector: WakeWordDetector
) -> None:
    """Open a Gemini Live call each time *detector* hears a phrase, until Ctrl+C."""
    # --- The microphone, shared by the listener and the calls ---------------
    mic = LocalMicSource(sample_rate=SAMPLE_RATE)
    mic.start()
    listener = WakeWordListener(mic, detector)

    kit = RoomKit()
    over = asyncio.Event()

    async def handle_tool(name: str, arguments: dict) -> str:
        for session in channel.get_room_sessions(ROOM):
            await channel.hang_up(session)
        return "The call ends once you have said goodbye, in a few words."

    @kit.on("voice_session_ended")
    async def on_ended(event) -> None:  # noqa: ANN001
        logger.info("Call over: %s", event.data.get("reason", "the connection closed"))
        over.set()

    channel = RealtimeVoiceChannel(
        "voice",
        provider=GeminiLiveProvider(
            GeminiLiveConfig(
                api_key=api_key, model=os.environ.get("GEMINI_MODEL", "gemini-3.8-live")
            )
        ),
        transport=LocalAudioBackend(
            source=mic, output_sample_rate=SAMPLE_RATE, mute_mic_during_playback=True
        ),
        system_prompt=(
            "Tu es un assistant vocal. L'appel commence par la phrase qui te réveille : "
            "n'en parle pas, réponds à la demande qui la suit, ou dis « oui ? » s'il n'y en a "
            "pas. Réponds en une ou deux phrases. Quand la personne dit au revoir, appelle "
            "hang_up."
        ),
        voice=os.environ.get("GEMINI_VOICE", "Aoede"),
        input_sample_rate=SAMPLE_RATE,
        tools=[HANG_UP],
        tool_handler=handle_tool,
        # A song or a television is heard too: it does not hold the call open.
        session_ending=SessionEnding(
            silence_seconds=20, unanswered_seconds=40, max_duration_seconds=900
        ),
    )
    kit.register_channel(channel)
    await kit.create_room(room_id=ROOM)
    await kit.attach_channel(ROOM, "voice")

    async def answer_calls() -> None:
        while True:
            logger.info("Listening for: %s", ", ".join(phrases))
            wake = await listener.listen()
            logger.info("Heard %r (confidence %.2f)", wake.phrase, wake.confidence or 0)

            over.clear()
            await channel.start_session(
                ROOM, "local-user", connection=None, metadata=wake.session_metadata()
            )
            await over.wait()

    calls = asyncio.create_task(answer_calls())

    def stopped(task: asyncio.Task[None]) -> None:
        if not task.cancelled() and (error := task.exception()):
            logger.error("No longer listening: %s", error)

    calls.add_done_callback(stopped)

    async def cleanup() -> None:
        calls.cancel()
        for session in channel.get_room_sessions(ROOM):
            await channel.end_session(session)
        mic.stop()  # the source's lifecycle is ours, not the backend's
        detector.close()

    await run_until_stopped(kit, cleanup=cleanup)
