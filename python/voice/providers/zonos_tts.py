"""Try a voice from the running ZONOS3 Mini server and save a WAV.

Run from roomkit-examples/python with the providers extra.

    uv run --locked --extra providers python -m voice.providers.zonos_tts --list
    uv run --locked --extra providers python -m voice.providers.zonos_tts --voice Gaspard

The server receives the text and selected speaker ID. No microphone or
audio upload is needed. Set ZONOS3_ACCESS_TOKEN for a protected server
or ZONOS3_SESSION_ID to include speakers cached in your own Studio session.
"""

from __future__ import annotations

import argparse
import asyncio
import base64
import os
import shutil
import subprocess
import wave
from pathlib import Path

from roomkit.voice import VoiceInfo
from roomkit_providers.tts.zonos import ZonosTTSConfig, ZonosTTSProvider


def select_voice(voices: list[VoiceInfo], name: str) -> VoiceInfo:
    for voice in voices:
        if voice.id == name:
            return voice
    matches = [v for v in voices if (v.name or "").casefold().startswith(name.casefold())]
    if len(matches) != 1:
        raise SystemExit("Choose a unique voice name or ID from --list.")
    return matches[0]


def save_wav(audio: bytes, output: Path, speed: float) -> float:
    if speed == 1.0:
        output.write_bytes(audio)
    else:
        # Keep the model's complete utterance and change tempo without changing pitch.
        ffmpeg = shutil.which("ffmpeg")
        if not ffmpeg:
            try:
                from imageio_ffmpeg import get_ffmpeg_exe
            except ImportError:
                raise SystemExit("--speed requires FFmpeg or the imageio-ffmpeg package.") from None
            ffmpeg = get_ffmpeg_exe()
        subprocess.run(
            [
                ffmpeg,
                "-v",
                "error",
                "-f",
                "wav",
                "-i",
                "pipe:0",
                "-af",
                f"atempo={speed}",
                "-f",
                "wav",
                "-y",
                str(output.resolve()),
            ],
            input=audio,
            check=True,
        )
    with wave.open(str(output), "rb") as wav:
        assert (wav.getnchannels(), wav.getsampwidth(), wav.getframerate()) == (1, 2, 44100)
        assert wav.getnframes() > 0
        return wav.getnframes() / wav.getframerate()


async def run(args: argparse.Namespace) -> None:
    # Keep the language independent of the voice so you can compare accents.
    provider = ZonosTTSProvider(
        ZonosTTSConfig(
            base_url=args.url,
            access_token=os.getenv("ZONOS3_ACCESS_TOKEN"),
            session_id=os.getenv("ZONOS3_SESSION_ID"),
            language=args.language,
            speaker_mode=args.mode,
            seed=args.seed,
        )
    )
    try:
        voices = await provider.list_voices()
        if args.list_voices:
            for voice in voices:
                print(f"{voice.id:28} {voice.name or ''}")
            return
        voice = select_voice(voices, args.voice)
        clip = await provider.synthesize(args.text, voice=voice.id)
    finally:
        await provider.close()

    prefix, encoded = clip.url.split(",", 1)
    assert prefix == "data:audio/wav;base64"
    audio = base64.b64decode(encoded, validate=True)
    seconds = save_wav(audio, args.output, args.speed)
    print(f"{voice.name or voice.id} → {args.output} ({seconds:.2f} s)")
    if args.play:
        player = shutil.which("afplay") or shutil.which("aplay")
        if not player:
            raise SystemExit("Open the WAV in your audio player. --play requires afplay or aplay.")
        subprocess.run([player, str(args.output.resolve())], check=True)


if __name__ == "__main__":
    parser = argparse.ArgumentParser(
        description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter
    )
    parser.add_argument("--url", default="http://127.0.0.1:1919", help="ZONOS3 server root")
    parser.add_argument("--list", "--list-voices", dest="list_voices", action="store_true")
    parser.add_argument("--voice", default="Gaspard", help="Speaker ID or unique name prefix")
    parser.add_argument("--mode", choices=("embedding", "reference"), default="embedding")
    parser.add_argument(
        "--speed",
        type=float,
        default=1.0,
        help="WAV tempo multiplier from 0.5 to 2 (default 1). Other speeds need FFmpeg.",
    )
    parser.add_argument("--seed", type=int, default=42, help="Sampling seed for comparisons")
    parser.add_argument("--language", default="fr-FR", help="Text language, e.g. fr-FR or en-US")
    parser.add_argument(
        "--text", default="Bonjour et bienvenue dans RoomKit. Comment puis-je vous aider ?"
    )
    parser.add_argument(
        "--output", type=Path, default=Path("zonos.wav"), help="WAV to write or replace"
    )
    parser.add_argument(
        "--play", action="store_true", help="Play the saved WAV through afplay or aplay"
    )
    args = parser.parse_args()
    if not 0.5 <= args.speed <= 2.0:
        parser.error("--speed must be between 0.5 and 2")
    asyncio.run(run(args))
