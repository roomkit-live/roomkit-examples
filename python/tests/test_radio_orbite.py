"""Full-Duplex TTS on a local peer, with the production WebSocket handshake."""

from __future__ import annotations

import argparse
import asyncio
import json
import wave
from collections.abc import AsyncIterator, Awaitable, Callable
from contextlib import asynccontextmanager
from pathlib import Path
from typing import Any

import pytest
from roomkit.voice.tts import GradiumTTSConfig, GradiumTTSProvider
from websockets.asyncio import client
from websockets.asyncio.server import ServerConnection, serve


async def read(ws: ServerConnection) -> Any:
    return json.loads(await ws.recv())


async def send(ws: ServerConnection, kind: str, **data: Any) -> None:
    await ws.send(json.dumps({"type": kind, **data}))


@asynccontextmanager
async def peer(
    monkeypatch: pytest.MonkeyPatch,
    script: Callable[[ServerConnection], Awaitable[None]],
    **config: Any,
) -> AsyncIterator[GradiumTTSProvider]:
    done = asyncio.get_running_loop().create_future()

    async def run(ws: ServerConnection) -> None:
        try:
            assert ws.request is not None and ws.request.headers["x-api-key"] == "fixture"
            await script(ws)
        except Exception as error:
            done.set_exception(error)
        else:
            done.set_result(None)

    connect = client.connect
    async with serve(run, "127.0.0.1", 0) as server:
        port = server.sockets[0].getsockname()[1]

        def local(url: str, **kwargs: Any) -> Any:
            assert url == "wss://us.api.gradium.ai/api/speech/tts"
            return connect(f"ws://127.0.0.1:{port}", **kwargs)

        monkeypatch.setattr(client, "connect", local)
        async with asyncio.timeout(5):
            yield GradiumTTSProvider(GradiumTTSConfig(api_key="fixture", **config))
            await done


async def test_radio_show_exports_audio_and_word_times(
    monkeypatch: pytest.MonkeyPatch, tmp_path: Path
) -> None:
    from voice.assistants import radio_orbite

    async def script(ws: ServerConnection) -> None:
        setup = await read(ws)
        assert setup["output_format"] == "pcm_48000"
        await send(ws, "ready", sample_rate=48000)
        for name, _, _ in radio_orbite.SCRIPT:
            assert (await read(ws))["speaker_id"] == sorted(radio_orbite.VOICES).index(name)
        assert (await read(ws))["type"] == "end_of_stream"
        await send(ws, "text", stream_id=0, text="Bonsoir", start_s=0.1, stop_s=0.4)
        await send(ws, "audio", audio="AQI=")
        await send(ws, "end_of_stream")

    monkeypatch.setenv("GRADIUM_API_KEY", "fixture")
    monkeypatch.setenv("GRADIUM_REGION", "us")
    output = tmp_path / "radio"
    async with peer(monkeypatch, script):
        await radio_orbite.main(
            argparse.Namespace(topic=None, model="", output=output, tracks=False)
        )
    assert json.loads((output / "words.json").read_text())[0]["speaker"] == "Chloé"
    with wave.open(str(output / "mix.wav")) as wav:
        assert wav.getframerate() == 48000 and wav.getnframes() == 1


async def test_radio_writer_preserves_partial_names_and_last_word() -> None:
    from voice.assistants.radio_orbite import parse_lines

    async def tokens() -> AsyncIterator[str]:
        for token in ("Chlo", "é|Bon", "soir.\nM", "ax|Salut."):
            yield token

    assert [(t.speaker, t.text) async for t in parse_lines(tokens())] == [
        ("Chloé", "Bonsoir."),
        ("Max", "Salut."),
    ]
