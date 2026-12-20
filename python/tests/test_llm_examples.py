"""Drive the public chat demos against a loopback endpoint."""

from __future__ import annotations

import asyncio
import json
from importlib.util import find_spec
from typing import Any
from unittest.mock import AsyncMock

import pytest

pytestmark = pytest.mark.skipif(
    find_spec("roomkit_providers") is None, reason="requires --extra providers"
)


@pytest.mark.parametrize("status", [200, 403])
async def test_anthropic_turn(
    monkeypatch: pytest.MonkeyPatch, capsys: pytest.CaptureFixture[str], status: int
) -> None:
    from agents.providers.anthropic_agent import ANSWER, answers
    from models import anthropic_ai as demo
    from roomkit_providers.llm.anthropic import Anthropic, AnthropicConfig

    assert demo.Anthropic is Anthropic
    received: list[tuple[bytes, Any]] = []

    async def reply(reader: asyncio.StreamReader, writer: asyncio.StreamWriter) -> None:
        try:
            head = (await reader.readuntil(b"\r\n\r\n")).split(b"\r\n")
            headers = dict(h.lower().split(b": ", 1) for h in head[1:] if h)
            body = await reader.readexactly(int(headers[b"content-length"]))
            received.append((head[0], json.loads(body)))
            if status == 200:
                data, kind = b"".join(answers()), "text/event-stream"
            else:
                data = b'{"type":"error","error":{"type":"permission_error","message":"Denied"}}'
                kind = "application/json"
            response = (
                f"HTTP/1.1 {status} Test\r\nContent-Type: {kind}\r\n"
                f"Content-Length: {len(data)}\r\nConnection: close\r\n\r\n"
            )
            writer.write(response.encode() + data)
            await writer.drain()
        finally:
            writer.close()
            await writer.wait_closed()

    monkeypatch.setenv("ANTHROPIC_API_KEY", "local-example")
    monkeypatch.setenv("NO_PROXY", "127.0.0.1")
    monkeypatch.setenv("no_proxy", "127.0.0.1")
    close = AsyncMock(wraps=Anthropic.close)

    async def tracked_close(provider: Anthropic) -> None:
        await close(provider)

    monkeypatch.setattr(Anthropic, "close", tracked_close)
    async with await asyncio.start_server(reply, "127.0.0.1", 0) as server:
        endpoint = f"http://127.0.0.1:{server.sockets[0].getsockname()[1]}"
        monkeypatch.setattr(
            demo, "AnthropicConfig", lambda **kw: AnthropicConfig(base_url=endpoint, **kw)
        )
        if status == 200:
            await asyncio.wait_for(demo.main(), 10)
        else:
            with pytest.raises(SystemExit, match="AI call failed"):
                async with asyncio.timeout(10):
                    await demo.main()

    close.assert_awaited_once()
    assert len(received) == 1
    request, payload = received[0]
    assert request == b"POST /v1/messages HTTP/1.1"
    assert payload["model"] == "claude-opus-5"
    assert "What is RoomKit?" in json.dumps(payload["messages"])
    output = capsys.readouterr().out
    assert "local-example" not in output
    assert (f"AI replied: {''.join(ANSWER)}" in output) == (status == 200)
