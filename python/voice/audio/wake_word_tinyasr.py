"""RoomKit — A wake phrase heard by TinyASR, whose license allows commercial use.

The call, in ``shared/wake_call.py``, is the one of ``voice/audio/wake_word.py``.
Only what hears the phrase differs: TinyASR replaces Kroko. Its code and weights are under the Apache
License 2.0. It uses almost no CPU in silence and more during speech, and similar
names wake it more often.

Until the phrase is heard, no audio leaves the computer.

Requirements:
    pip install "roomkit-providers[local-audio]>=0.31.1"
    python -m roomkit_providers.local_models download tinyasr-fr-de

Run with:
    GEMINI_API_KEY=... uv run --locked --extra realtime-gemini --extra local-audio --extra tinyasr python -m voice.audio.wake_word_tinyasr

Environment variables:
    GEMINI_API_KEY      (required) Gemini API key
    GEMINI_MODEL        Model name (default: gemini-3.8-live)
    GEMINI_VOICE        Voice preset (default: Aoede)
    WAKE_PHRASES        French phrases to listen for, separated by commas
                        (default: salut marcel)
    MAX_DISTANCE        Accepted difference in sound, from 0 to 1. Lower it, to
                        0.0625 for example, if similar names open a call
                        (default: 0.125)

Say goodbye, or nothing for 20 seconds, to hang up and listen for the phrase
again. Press Ctrl+C to stop.
"""

from __future__ import annotations

import asyncio
import os

from roomkit_providers.pipeline.wake import TinyAsrWakeWordConfig, TinyAsrWakeWordDetector

from shared import require_env, setup_logging
from shared.wake_call import serve_wake_calls

setup_logging("wake_word_tinyasr")


async def main() -> None:
    api_key = require_env("GEMINI_API_KEY")["GEMINI_API_KEY"]

    # --- What recognizes the phrase, on this machine ------------------------
    phrases = os.environ.get("WAKE_PHRASES", "salut marcel").split(",")
    detector = TinyAsrWakeWordDetector.french(
        phrases,
        TinyAsrWakeWordConfig(max_distance=float(os.environ.get("MAX_DISTANCE", "0.125"))),
    )
    await serve_wake_calls(api_key, phrases, detector)


if __name__ == "__main__":
    asyncio.run(main())
