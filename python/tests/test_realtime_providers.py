"""Run the speech examples with their real clients and loopback service endpoints."""

import asyncio
import json
from contextlib import asynccontextmanager
from functools import partial

import pytest
import websockets

pytest.importorskip("roomkit_providers")


@asynccontextmanager
async def service():
    clients = asyncio.Queue()

    async def listen(ws):
        await clients.put(ws)
        await ws.wait_closed()

    async with asyncio.timeout(20), websockets.serve(listen, "127.0.0.1", 0) as server:
        port = server.sockets[0].getsockname()[1]
        yield f"ws://127.0.0.1:{port}/live", clients


async def test_openai_image_round_trip(monkeypatch, tmp_path, capsys):
    from realtime import realtime_voice_openai_image as demo

    image = tmp_path / "view.png"
    image.write_bytes(b"png")
    monkeypatch.setenv("IMAGE", str(image))
    monkeypatch.setenv("OPENAI_API_KEY", "example")
    monkeypatch.setenv("IMAGE_DETAIL", "low")
    async with service() as (url, clients), asyncio.TaskGroup() as tasks:
        monkeypatch.setattr(
            demo, "OpenAIRealtimeConfig", partial(demo.OpenAIRealtimeConfig, base_url=url)
        )
        tasks.create_task(demo.main())
        ws = await clients.get()
        session = json.loads(await ws.recv())["session"]
        assert session["audio"]["input"]["format"]["rate"] == 24000
        await ws.send('{"type":"session.updated","session":{"id":"test"}}')
        part = json.loads(await ws.recv())["item"]["content"][-1]
        assert part == {
            "type": "input_image",
            "image_url": "data:image/png;base64,cG5n",
            "detail": "low",
        }
        assert json.loads(await ws.recv())["type"] == "response.create"
        await ws.send('{"type":"response.created"}')
        await ws.send('{"type":"response.output_audio_transcript.done","transcript":"A bridge."}')
        await ws.send('{"type":"response.done","response":{"status":"completed"}}')
    assert "The model says: A bridge." in capsys.readouterr().out


async def test_gemini_background_tool_returns_to_the_same_turn(monkeypatch, tmp_path):
    from realtime import realtime_background_tools as demo

    monkeypatch.setattr(demo, "TOOL_SECONDS", 0.1)
    monkeypatch.setattr(demo, "THINKING_LEVEL", "low")
    monkeypatch.setattr(demo, "MODEL", "gemini-3.8-live-extended-thinking")
    async with service() as (url, clients), asyncio.TaskGroup() as tasks:
        monkeypatch.setattr(demo, "GeminiLiveConfig", partial(demo.GeminiLiveConfig, base_url=url))
        call = tasks.create_task(demo.run("example", tmp_path / "output"))
        ws = await clients.get()
        setup = json.loads(await ws.recv())["setup"]
        assert setup["generationConfig"]["thinkingConfig"]["thinkingLevel"] == "LOW"
        await ws.send('{"setupComplete":{"sessionId":"test"}}')
        assert "blue widget" in str(json.loads(await ws.recv()))
        lookup = {"id": "one", "name": "check_inventory", "args": {"item": "blue widget"}}
        await ws.send(json.dumps({"toolCall": {"functionCalls": [lookup]}}))
        result = json.loads(await ws.recv())["toolResponse"]["functionResponses"]
        assert len(result) == 1 and result[0]["id"] == "one"
        assert "Lyon" in str(result[0]["response"])
        await ws.send(
            json.dumps(
                {
                    "serverContent": {
                        "outputTranscription": {"text": "In stock.", "finished": True},
                        "interactionStatus": "IDLE",
                        "turnComplete": True,
                    }
                }
            )
        )
    assert call.result()["response_ends"] == 1
