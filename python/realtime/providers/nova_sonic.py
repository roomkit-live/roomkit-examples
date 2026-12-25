"""Talk to Amazon Nova 2.5 Sonic with a headset and a local lookup tool.

Run from roomkit-examples/python with an authenticated AWS CLI profile.
    uv run --locked --extra providers --extra local-audio python -m realtime.providers.nova_sonic --profile roomkit

This sends microphone audio to Bedrock and incurs charges. Ask for the
colour of box seven. You should hear "turquoise" and see both transcripts.
Press Ctrl+C to hang up. The call ends automatically after two minutes.
"""

from __future__ import annotations

import argparse
import asyncio
import json
import os
import subprocess
from typing import Any

from roomkit import RealtimeVoiceChannel, RoomKit
from roomkit.voice import VoiceSession
from roomkit_providers.local_audio import LocalAudioBackend
from roomkit_providers.realtime.bedrock import NovaSonicConfig, NovaSonicProvider

from shared.env import require_env

BOX_COLOUR = {
    "name": "box_colour",
    "description": "Look up the colour of a numbered box in the demo shop.",
    "parameters": {
        "type": "object",
        "properties": {"number": {"type": "integer"}},
        "required": ["number"],
    },
}


async def lookup(name: str, arguments: dict[str, Any]) -> str:
    if name == "box_colour" and arguments.get("number") == 7:
        print("RoomKit found box 7.")
        return "turquoise"
    return "Box not found."


def sonic_config(region: str, profile: str | None) -> NovaSonicConfig:
    """The AWS SDK signs both the request and each audio event."""
    if profile:
        # Keep the CLI's temporary credentials in memory for this call.
        try:
            result = subprocess.run(
                [
                    "aws",
                    "configure",
                    "export-credentials",
                    "--profile",
                    profile,
                    "--format",
                    "process",
                ],
                capture_output=True,
                check=True,
                timeout=20,
            )
            credentials = json.loads(result.stdout)
            return NovaSonicConfig(
                region=region,
                access_key_id=credentials["AccessKeyId"],
                secret_access_key=credentials["SecretAccessKey"],
                session_token=credentials.get("SessionToken"),
            )
        except (OSError, subprocess.SubprocessError, ValueError, KeyError, TypeError):
            raise SystemExit("Check AWS CLI v2 and sign in to the selected profile.") from None

    env = require_env("AWS_ACCESS_KEY_ID", "AWS_SECRET_ACCESS_KEY")
    return NovaSonicConfig(
        region=region,
        access_key_id=env["AWS_ACCESS_KEY_ID"],
        secret_access_key=env["AWS_SECRET_ACCESS_KEY"],
        session_token=os.getenv("AWS_SESSION_TOKEN"),
    )


async def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--profile", help="AWS CLI profile. Omit to use AWS credential variables.")
    parser.add_argument("--region", default="us-east-1", help="Sonic region (default us-east-1)")
    parser.add_argument("--voice", default="ambre", help="Sonic voice ID (default ambre)")
    args = parser.parse_args()

    provider = NovaSonicProvider(sonic_config(args.region, args.profile))
    transport = LocalAudioBackend(
        input_sample_rate=16000,
        output_sample_rate=24000,
        block_duration_ms=20,
        mute_mic_during_playback=False,  # Wear headphones so you can interrupt Sonic.
    )
    channel = RealtimeVoiceChannel(
        "voice",
        provider=provider,
        transport=transport,
        voice=args.voice,
        input_sample_rate=16000,
        output_sample_rate=24000,
        system_prompt=(
            "Answer briefly in the caller's language. For box colours always call box_colour "
            "with the requested number and wait for the result. Never guess a colour."
        ),
        tools=[BOX_COLOUR],
        tool_handler=lookup,
    )
    failed = asyncio.Event()

    def error(session: VoiceSession, code: str, message: str) -> None:
        print(f"Sonic error ({code}). Ending the call.")
        failed.set()

    def transcript(session: VoiceSession, text: str, role: str, final: bool) -> None:
        if final:
            print(f"{role}  {text}", flush=True)

    provider.on_error(error)
    provider.on_transcription(transcript)
    kit = RoomKit()
    try:
        kit.register_channel(channel)
        room = await kit.create_room()
        await kit.attach_channel(room.id, "voice")
        print(f"Sending microphone audio to Bedrock in {args.region}. Press Ctrl+C to hang up.")
        session = await channel.start_session(room.id, "caller", connection=None)
        try:
            print("Ask « De quelle couleur est la boîte numéro sept ? »")
            async with asyncio.timeout(120):
                await failed.wait()
            raise SystemExit(1)
        except TimeoutError:
            print("Two-minute call complete.")
        finally:
            await channel.end_session(session)
    finally:
        await kit.close()


if __name__ == "__main__":
    try:
        asyncio.run(main())
    except KeyboardInterrupt:
        pass
