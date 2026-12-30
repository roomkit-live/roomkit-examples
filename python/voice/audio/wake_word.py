"""RoomKit — A wake phrase you type, recognized on this machine, opens a call.

No model is trained and nothing is recorded: write any French phrase of two
words or more and say it. The microphone belongs to a ``LocalMicSource``, which
keeps the last seconds in memory. ``WakeWordListener`` listens to it between two
calls, and the session replays the audio from the phrase on, so "Salut Marcel,
quelle heure est-il ?" in one breath is answered at once. That call is in
``shared/wake_call.py``.

Until the phrase is heard, no audio leaves the computer. The detector uses about
6 % of one core.

Requirements:
    pip install "roomkit-providers[local-audio,sherpa-pipeline]>=0.31.0"
    python -m roomkit_providers.local_models download zipformer-fr-kroko-2025-08-06
    (the weights are for noncommercial use)

Run with:
    GEMINI_API_KEY=... uv run --locked --extra realtime-gemini --extra local-audio --extra sherpa-onnx python -m voice.audio.wake_word

Environment variables:
    GEMINI_API_KEY      (required) Gemini API key
    GEMINI_MODEL        Model name (default: gemini-3.8-live)
    GEMINI_VOICE        Voice preset (default: Aoede)
    WAKE_PHRASES        Phrases to listen for, separated by commas
                        (default: salut marcel)
    MAX_DISTANCE        Accepted difference in sound, from 0 to 1. Raise it if
                        the phrase is missed (default: 0.125)

Say goodbye, or nothing for 20 seconds, to hang up and listen for the phrase
again. Press Ctrl+C to stop.
"""

from __future__ import annotations

import asyncio
import os

from roomkit_providers.pipeline.wake import SherpaOnnxWakeWordConfig, SherpaOnnxWakeWordDetector

from shared import require_env, setup_logging
from shared.wake_call import serve_wake_calls

setup_logging("wake_word")


async def main() -> None:
    api_key = require_env("GEMINI_API_KEY")["GEMINI_API_KEY"]

    # --- What recognizes the phrase, on this machine ------------------------
    phrases = os.environ.get("WAKE_PHRASES", "salut marcel").split(",")
    detector = SherpaOnnxWakeWordDetector.kroko_fr(
        phrases,
        SherpaOnnxWakeWordConfig(max_distance=float(os.environ.get("MAX_DISTANCE", "0.125"))),
    )
    await serve_wake_calls(api_key, phrases, detector)


if __name__ == "__main__":
    asyncio.run(main())
