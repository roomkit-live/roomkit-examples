"""Compare two synchronized tracks in a running HTTP audio/L16 monitor.

From roomkit-examples/python, open Monitor in Studio, then run
    uv run --locked --extra providers python -m realtime.providers.audio_telemetry

To check the receiver before installing RoomKit, run this file with --preview.
That mode uses Python and curl only. Both simulations send synthetic speech on
macOS or test tones elsewhere. Neither needs a microphone or API key.

For a live conversation, set GEMINI_API_KEY and run
    uv run --locked --extra providers --extra local-audio --extra webrtc-aec --extra realtime-gemini python -m realtime.providers.audio_telemetry --gemini

Use headphones. Gemini Live receives your voice and may incur charges. The
receiver gets raw microphone audio and the playback reference. Use a trusted
receiver and audio you have permission to share. Press Ctrl+C to finish.
"""

from __future__ import annotations

import argparse
import asyncio
import math
import os
import struct
import subprocess
import sys
import tempfile
import uuid
import wave
from array import array
from collections.abc import AsyncIterator
from contextlib import AsyncExitStack, asynccontextmanager
from pathlib import Path
from typing import TYPE_CHECKING
from urllib.parse import urlencode, urlsplit

if TYPE_CHECKING:
    from roomkit.voice import AudioFrame, VoiceSession
    from roomkit_providers.audio_telemetry import AudioTelemetry

RATE = 24_000
BLOCK_MS = 20
BLOCK_BYTES = RATE * BLOCK_MS // 1000 * 2
DEFAULT_URL = "http://127.0.0.1:8000/v1/ingest"


def signals() -> tuple[bytes, bytes]:
    """Render locally. No downloads, audio devices or sample files required."""
    if sys.platform == "darwin":
        with tempfile.TemporaryDirectory() as directory:
            path = Path(directory) / "voice.wav"

            def speak(text: str, speed: int) -> bytes:
                output = ["-o", str(path), "--file-format=WAVE", f"--data-format=LEI16@{RATE}"]
                subprocess.run(["/usr/bin/say", "-r", str(speed), *output, text], check=True)
                with wave.open(str(path)) as wav:
                    if (wav.getnchannels(), wav.getsampwidth(), wav.getframerate()) != (1, 2, RATE):
                        raise wave.Error("Unexpected speech format")
                    return wav.readframes(wav.getnframes())

            try:
                return speak("Can we move my meeting to Friday morning?", 165), speak(
                    "Friday at nine is available. Does that work for you?", 185
                )
            except (OSError, subprocess.CalledProcessError, wave.Error):
                pass

    print("Using 440 Hz and 660 Hz tones. Speech detection may stay inactive.")

    def tone(hz: int) -> bytes:
        cycle = b"".join(
            struct.pack("<h", int(9000 * math.sin(math.tau * hz * i / RATE))) for i in range(RATE)
        )
        return cycle * 3

    return tone(440), tone(660)


async def frames() -> AsyncIterator[tuple[bytes, bytes]]:
    left, right = signals()
    # The first reply overlaps. The second follows a pause. Always publish
    # silence on the idle track so both uploads stay on the same sample clock.
    pause = bytes(RATE * 2)
    start = max(0, len(left) - len(pause))
    turn = start + len(right) + len(pause)
    caller_pcm = left.ljust(turn, b"\0") + left + pause
    agent_pcm = bytes(start) + right + pause + bytes(len(left)) + pause + right + pause
    loop = asyncio.get_running_loop()
    origin = loop.time()
    for offset in range(0, max(len(caller_pcm), len(agent_pcm)), BLOCK_BYTES):
        await asyncio.sleep(max(0, origin + offset / (2 * RATE) - loop.time()))
        end = offset + BLOCK_BYTES
        yield (
            caller_pcm[offset:end].ljust(BLOCK_BYTES, b"\0"),
            agent_pcm[offset:end].ljust(BLOCK_BYTES, b"\0"),
        )


async def simulate(caller: AudioTelemetry, agent: AudioTelemetry) -> None:
    async for left, right in frames():
        if not caller.push_pcm(left, RATE) or not agent.push_pcm(right, RATE):
            return  # close() reports the transport failure outside the callback.


def l16(pcm: bytes) -> bytes:
    """Only curl needs the byte swap. AudioTelemetry handles it for RoomKit."""
    samples = array("h", pcm)
    samples.byteswap()
    return samples.tobytes()


@asynccontextmanager
async def preview_track(
    endpoint: str, source: str, track: str
) -> AsyncIterator[asyncio.StreamWriter]:
    """Receiver smoke test only. Keep curl out of the live audio callback."""
    query = urlencode({"source": source, "track": track, "offset_ms": 0})
    url = endpoint + ("&" if "?" in endpoint else "?") + query
    options = ["-q", "-fsS", "--http1.1", "--max-time", "45", "--globoff"]
    headers = ["-H", "Expect:", "-H", f"Content-Type: audio/L16; rate={RATE}; channels=1"]
    proc = await asyncio.create_subprocess_exec(
        "curl",
        *options,
        *headers,
        "-X",
        "POST",
        "-T",
        "-",
        url,
        stdin=asyncio.subprocess.PIPE,
        stdout=asyncio.subprocess.DEVNULL,
    )
    assert proc.stdin is not None
    try:
        yield proc.stdin
    finally:
        proc.stdin.close()
        if await proc.wait():
            raise SystemExit("Preview upload failed. Check the receiver and --endpoint.")


async def converse(caller: AudioTelemetry, agent: AudioTelemetry) -> None:
    from roomkit import RealtimeVoiceChannel, RoomKit
    from roomkit_providers.local_audio import LocalAudioBackend
    from roomkit_providers.realtime.gemini import GeminiLiveConfig, GeminiLiveProvider

    from shared import build_aec

    key = os.environ["GEMINI_API_KEY"]
    aec = build_aec(RATE, BLOCK_MS)
    if aec is None:
        raise SystemExit(
            "The paired capture tap needs echo cancellation. Use --extra webrtc-aec and AEC=webrtc."
        )
    transport = LocalAudioBackend(
        input_sample_rate=RATE,
        output_sample_rate=RATE,
        block_duration_ms=BLOCK_MS,
        mute_mic_during_playback=False,
        aec=aec,
    )
    stopped = asyncio.Event()
    failed = False

    tracks = {"transport_raw": caller, "aec_reference": agent}

    def publish(session: VoiceSession, stage: str, frame: AudioFrame) -> None:
        # The backend supplies both frames at capture pace, including silence.
        track = tracks.get(stage)
        if track is not None and not track.push_frame(frame):
            stopped.set()

    unsubscribe = transport.on_aec_tap(publish)
    assert unsubscribe is not None
    provider = GeminiLiveProvider(
        GeminiLiveConfig(api_key=key, model=os.getenv("GEMINI_MODEL", "gemini-3.8-live"))
    )

    def error(session: VoiceSession, code: str, message: str) -> None:
        nonlocal failed
        failed = True
        print(f"Gemini Live error ({code}).", file=sys.stderr)
        stopped.set()

    provider.on_error(error)
    channel = RealtimeVoiceChannel(
        "voice",
        provider=provider,
        transport=transport,
        input_sample_rate=RATE,
        output_sample_rate=RATE,
        voice=os.getenv("GEMINI_VOICE", "Aoede"),
        system_prompt="Answer briefly in the caller's language.",
    )
    kit = RoomKit()
    try:
        kit.register_channel(channel)
        room = await kit.create_room()
        await kit.attach_channel(room.id, "voice")
        session = await channel.start_session(room.id, "caller", connection=None)
        try:
            print("Talk to Gemini Live. Wear headphones. Press Ctrl+C to finish.", flush=True)
            await stopped.wait()
        finally:
            await channel.end_session(session)
    finally:
        unsubscribe()
        await kit.close()
    if failed:
        raise SystemExit(1)


async def main() -> None:
    parser = argparse.ArgumentParser(description="Send two synchronized tracks to Monitor.")
    parser.add_argument(
        "--endpoint", default=DEFAULT_URL, help=f"Full upload URL (default {DEFAULT_URL})"
    )
    mode = parser.add_mutually_exclusive_group()
    mode.add_argument(
        "--preview", action="store_true", help="Check the receiver with Python and curl only"
    )
    mode.add_argument(
        "--gemini",
        action="store_true",
        help="Use your microphone and Gemini Live instead of simulated audio",
    )
    args = parser.parse_args()

    target = urlsplit(args.endpoint)
    if (
        target.scheme not in ("http", "https")
        or not target.hostname
        or target.username
        or target.password
        or target.fragment
    ):
        parser.error("Use an HTTP(S) endpoint without embedded credentials.")
    if args.gemini and not os.environ.get("GEMINI_API_KEY"):
        parser.error("Set GEMINI_API_KEY to talk to Gemini.")

    source = f"roomkit-{uuid.uuid4().hex[:8]}"
    name = "Gemini" if args.gemini else "Agent"
    print(f"Open Monitor and look for {source} (Caller + {name}).", flush=True)
    if args.preview:
        print("Receiver preview using curl. No RoomKit bindings loaded.", flush=True)
        try:
            async with (
                preview_track(args.endpoint, source, "Caller") as a,
                preview_track(args.endpoint, source, "Agent") as b,
            ):
                async for left, right in frames():
                    a.write(l16(left))
                    b.write(l16(right))
                    await asyncio.gather(a.drain(), b.drain())
        except FileNotFoundError:
            raise SystemExit("Install curl to use --preview.") from None
        print("Preview complete.")
        return

    from roomkit.providers.ai import ProviderError
    from roomkit_providers.audio_telemetry import AudioTelemetry

    if args.gemini:
        print(
            f"Sharing microphone and playback with {target.hostname}. Sending your voice to Gemini Live.",
            flush=True,
        )
    try:
        async with AsyncExitStack() as stack:
            caller = AudioTelemetry(args.endpoint, source, "Caller", RATE)
            stack.push_async_callback(caller.close)
            agent = AudioTelemetry(args.endpoint, source, name, RATE)
            stack.push_async_callback(agent.close)
            await (converse if args.gemini else simulate)(caller, agent)
    except ProviderError as exc:
        detail = f"HTTP {exc.status_code}" if exc.status_code else str(exc)
        raise SystemExit(
            f"Audio session failed ({detail}). Check the receiver and --endpoint."
        ) from None
    print("Both tracks closed.")


if __name__ == "__main__":
    try:
        asyncio.run(main())
    except KeyboardInterrupt:
        print("Stopped.")
