"""Drive the public chat demos against a loopback endpoint."""

from __future__ import annotations

import ast
import asyncio
import json
from importlib import import_module
from importlib.util import find_spec
from pathlib import Path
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


async def test_responses_refreshes_tokens_and_refuses_signed_out_requests(
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    from models import openai_responses_token_source as demo

    monkeypatch.setenv("NO_PROXY", "127.0.0.1")
    monkeypatch.setenv("no_proxy", "127.0.0.1")
    requests = []
    original = demo.answer

    def capture(body, token):
        requests.append((body, token))
        return original(body, token)

    monkeypatch.setattr(demo, "answer", capture)
    messages = []
    monkeypatch.setattr(demo.logger, "info", lambda fmt, *args: messages.append(fmt % args))
    await asyncio.wait_for(demo.main(), 10)
    assert [token for _, token in requests] == [f"user-token-{i:04d}" for i in (1, 2, 3)]
    assert all(body["store"] is False for body, _ in requests)
    assert requests[1][0]["input"][-1]["type"] == "function_call_output"
    log = "\n".join(messages)
    assert "Order 42 shipped today." in log
    assert "user-token-" not in log
    assert "[***]" in log
    assert "before_request=True" in log
    assert "must sign in again" in log


def test_examples_use_public_native_chat_clients() -> None:
    """The SDK transport demo is the only client with a custom HTTP policy."""
    root = Path(__file__).resolve().parents[1]
    native = set()
    for folder in root.iterdir():
        if not folder.is_dir() or folder.name.startswith((".", "_")) or folder.name == "tests":
            continue
        for path in folder.rglob("*.py"):
            tree = ast.parse(path.read_text(encoding="utf-8"), filename=str(path))
            for node in ast.walk(tree):
                if not isinstance(node, ast.ImportFrom) or not node.module:
                    continue
                if node.module.startswith("roomkit_providers.llm."):
                    # The Ergo demo tracks two Git-only clients beyond the release wheel.
                    if node.module in (
                        "roomkit_providers.llm.bedrock",
                        "roomkit_providers.llm.vercel",
                    ):
                        continue
                    module = import_module(node.module)
                    for alias in node.names:
                        assert alias.name in module.__all__, path
                        native.add(alias.name)
                if node.module != "roomkit" and not node.module.startswith("roomkit.providers."):
                    continue
                for alias in node.names:
                    name = alias.name
                    if name in ("AIProvider", "MockAIProvider"):
                        continue
                    if name.endswith("AIProvider") or name in (
                        "GeminiVertexProvider",
                        "create_vllm_provider",
                    ):
                        assert path == root / "models/openai_outbound_policy.py", (path, name)
                        assert name == "OpenAIAIProvider"
    assert {"Anthropic", "OpenAI", "Gemini", "GeminiVertex", "Ollama", "VLLM", "LlamaCpp"} <= native
