"""Drive the public chat demos against a loopback endpoint."""

from __future__ import annotations

import ast
import asyncio
import json
import os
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
    from roomkit_providers.llm.anthropic import Anthropic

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
        monkeypatch.setenv("ANTHROPIC_BASE_URL", endpoint)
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

    for key in ("no_proxy", "NO_PROXY"):
        monkeypatch.delenv(key, raising=False)
    for key in ("HTTP_PROXY", "http_proxy"):
        monkeypatch.setenv(key, "http://127.0.0.1:1")
    requests = []
    original = demo.answer

    def capture(body, token):
        requests.append((body, token))
        return original(body, token)

    monkeypatch.setattr(demo, "answer", capture)
    messages = []
    monkeypatch.setattr(demo.logger, "info", lambda fmt, *args: messages.append(fmt % args))
    await asyncio.wait_for(demo.main(), 10)
    assert "NO_PROXY" not in os.environ and "no_proxy" not in os.environ
    assert [token for _, token in requests] == [f"user-token-{i:04d}" for i in (1, 2, 3)]
    assert all(body["store"] is False for body, _ in requests)
    assert requests[1][0]["input"][-1]["type"] == "function_call_output"
    log = "\n".join(messages)
    assert "Order 42 shipped today." in log
    assert "user-token-" not in log
    assert "[***]" in log
    assert "before_request=True" in log
    assert "must sign in again" in log


@pytest.mark.parametrize("vendor", ["kimi", "minimax"])
async def test_denial_stops_the_demo_before_its_follow_up(vendor, monkeypatch) -> None:
    demo = import_module(f"models.{vendor}_ai")
    requests = []

    async def deny(reader, writer):
        try:
            head = await reader.readuntil(b"\r\n\r\n")
            requests.append(head.splitlines()[0])
            writer.write(
                b"HTTP/1.1 403 Forbidden\r\nContent-Length: 0\r\nConnection: close\r\n\r\n"
            )
            await writer.drain()
        finally:
            writer.close()
            await writer.wait_closed()

    async with await asyncio.start_server(deny, "127.0.0.1", 0) as server:
        endpoint = f"http://127.0.0.1:{server.sockets[0].getsockname()[1]}/v1"
        monkeypatch.setenv(f"{vendor.upper()}_API_KEY", "local-example")
        monkeypatch.setenv(f"{vendor.upper()}_BASE_URL", endpoint)
        monkeypatch.setenv("NO_PROXY", "127.0.0.1")
        monkeypatch.setenv("no_proxy", "127.0.0.1")
        with pytest.raises(SystemExit, match="AI call failed"):
            async with asyncio.timeout(10):
                await demo.main()
    assert requests == [b"POST /v1/chat/completions HTTP/1.1"]


def _is_chat_constructor(name: str) -> bool:
    if name in ("AIProvider", "MockAIProvider"):
        return False
    return name.endswith("AIProvider") or name in ("GeminiVertexProvider", "create_vllm_provider")


def _check_imports(path: Path, native: set[str]) -> set[str]:
    sdk = set()
    tree = ast.parse(path.read_text(encoding="utf-8"), filename=str(path))
    for node in ast.walk(tree):
        if not isinstance(node, ast.ImportFrom) or not node.module:
            continue
        names = {alias.name for alias in node.names}
        if node.module == "roomkit" or node.module.startswith(
            ("roomkit.providers.", "roomkit.video")
        ):
            sdk.update(name for name in names if _is_chat_constructor(name))
            sdk.update(
                name
                for name in names
                if name.endswith(("ImageProvider", "VisionProvider"))
                and name
                not in {
                    "VisionProvider",
                    "MockVisionProvider",
                    "ImageProvider",
                    "MockImageProvider",
                }
            )
        if not node.module.startswith(
            ("roomkit_providers.llm.", "roomkit_providers.image.", "roomkit_providers.vision.")
        ):
            continue
        # The Ergo demo tracks two Git-only clients beyond the release wheel.
        if node.module in ("roomkit_providers.llm.bedrock", "roomkit_providers.llm.vercel"):
            continue
        module = import_module(node.module)
        assert names <= set(module.__all__), path
        native.update(names)
    return sdk


def test_examples_use_public_native_chat_image_and_vision_clients() -> None:
    root = Path(__file__).resolve().parents[1]
    native: set[str] = set()
    sdk = {}
    for folder in root.iterdir():
        if not folder.is_dir() or folder.name.startswith((".", "_")) or folder.name == "tests":
            continue
        for path in folder.rglob("*.py"):
            if names := _check_imports(path, native):
                sdk[path.relative_to(root)] = names
    assert {
        "OpenAIImage",
        "GeminiImage",
        "MetaImage",
        "AzureImage",
        "OpenRouterImage",
        "XAIImage",
        "OpenAIVision",
        "GeminiVision",
    } <= native
    assert {"Anthropic", "OpenAI", "Gemini", "GeminiVertex", "Ollama", "VLLM", "LlamaCpp"} <= native
    assert sdk == {}


async def test_outbound_policy_accepts_public_chat_and_refuses_metadata(
    caplog: pytest.LogCaptureFixture,
) -> None:
    from models import openai_outbound_policy as demo

    with caplog.at_level("INFO", logger=demo.logger.name):
        await demo.ask("https://models.example.com/v1")
        await demo.ask("http://169.254.169.254/v1")
    messages = [record.getMessage() for record in caplog.records if record.name == demo.logger.name]
    assert messages[0] == "https://models.example.com/v1 answered: Hi!"
    assert messages[1].startswith("http://169.254.169.254/v1 refused:")
    assert len(messages) == 2


def test_outbound_policy_covers_both_clients() -> None:
    demo = Path(__file__).resolve().parents[1] / "models/openai_outbound_policy.py"
    tree = ast.parse(demo.read_text(encoding="utf-8"))
    clients = {"OpenAI", "OpenAIImage"}
    checked = set()
    for call in ast.walk(tree):
        if not isinstance(call, ast.Call) or not isinstance(call.func, ast.Name):
            continue
        if call.func.id in clients:
            kwargs = {arg.arg: ast.unparse(arg.value) for arg in call.keywords}
            assert kwargs.get("transport") == "PublicOnly(endpoint)"
            checked.add(call.func.id)
    assert checked == clients


@pytest.mark.parametrize("failed", [False, True])
async def test_supervisor_releases_all_clients_after_the_room(
    failed: bool,
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    from orchestration import orchestration_supervisor_parallel_tasks as demo

    monkeypatch.setenv("ANTHROPIC_API_KEY", "local-example")
    monkeypatch.setenv("ANTHROPIC_BASE_URL", "http://127.0.0.1:1")
    monkeypatch.setattr(
        demo.CLIChannel,
        "run",
        AsyncMock(side_effect=RuntimeError("console failed") if failed else None),
    )
    order = []
    close_room = demo.RoomKit.close
    close_client = demo.Anthropic.close

    async def room_closed(room):
        await close_room(room)
        order.append("room")

    async def client_closed(client):
        await close_client(client)
        order.append(client)

    monkeypatch.setattr(demo.RoomKit, "close", room_closed)
    monkeypatch.setattr(demo.Anthropic, "close", client_closed)
    if failed:
        with pytest.raises(RuntimeError, match="console failed"):
            await demo.main()
    else:
        await demo.main()
    assert order[0] == "room"
    assert len(order[1:]) == len({id(client) for client in order[1:]}) == 3
    assert all(isinstance(client, demo.Anthropic) for client in order[1:])


async def test_schema_demo_closes_unsupported_client(monkeypatch: pytest.MonkeyPatch) -> None:
    from agents import ai_response_schema as demo

    provider = demo.MockAIProvider(response_schema=False)
    closed = AsyncMock()
    monkeypatch.setattr(provider, "close", closed)
    monkeypatch.setattr(demo, "build_provider", lambda _: provider)
    await demo.main("mock")
    closed.assert_awaited_once()


def test_schema_vision_uses_the_same_gateway_as_chat(monkeypatch: pytest.MonkeyPatch) -> None:
    from agents import ai_response_schema as demo

    monkeypatch.setenv("OPENAI_API_KEY", "local-example")
    monkeypatch.setenv("OPENAI_BASE_URL", "http://127.0.0.1:8123/v1")
    monkeypatch.setattr("roomkit_providers.vision.openai.OpenAIVision", lambda config: config)
    assert demo.build_vision("openai").base_url == "http://127.0.0.1:8123/v1"


async def test_meeting_refuses_unsupported_route_before_synthesizing(
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    from conferencing import meeting_transcription as demo

    synthesize = AsyncMock()
    monkeypatch.setattr(demo, "synthesize_meeting", synthesize)
    monkeypatch.setattr(demo.sys, "argv", ["meeting_transcription"])
    monkeypatch.setenv("GEMINI_API_KEY", "local-test")
    monkeypatch.setenv("GOOGLE_GEMINI_BASE_URL", "https://private.invalid")
    with pytest.raises(ValueError, match="GOOGLE_GEMINI_BASE_URL"):
        await demo.main()
    synthesize.assert_not_awaited()


@pytest.mark.parametrize("name", ["ai_image_reference", "ai_attached_media"])
async def test_media_setup_failure_releases_room_and_client(
    name: str, monkeypatch: pytest.MonkeyPatch
) -> None:
    demo = import_module("agents." + name)
    provider = demo.MockAIProvider()
    room = demo.RoomKit()
    room_closed = AsyncMock(wraps=room.close)
    provider_closed = AsyncMock()
    monkeypatch.setattr(room, "close", room_closed)
    monkeypatch.setattr(provider, "close", provider_closed)
    monkeypatch.setattr(demo, "provider_for", lambda _: provider)
    monkeypatch.setattr(demo, "RoomKit", lambda **kwargs: room)
    monkeypatch.setattr(
        room, "attach_channel", AsyncMock(side_effect=RuntimeError("attach failed"))
    )
    with pytest.raises(RuntimeError, match="attach failed"):
        await demo.main("mock")
    room_closed.assert_awaited_once()
    provider_closed.assert_awaited_once()


async def test_microphone_setup_failure_closes_the_room_first(
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    from roomkit import AIChannel, WebSocketChannel
    from roomkit.providers.ai import MockAIProvider
    from voice.assistants import voice_gemini as demo

    monkeypatch.setenv("GEMINI_API_KEY", "local-example")
    for name in (
        "GOOGLE_GENAI_USE_ENTERPRISE",
        "GOOGLE_GENAI_USE_VERTEXAI",
        "GOOGLE_GEMINI_BASE_URL",
    ):
        monkeypatch.delenv(name, raising=False)
    kit = demo.RoomKit()
    close = kit.close
    attach = kit.attach_channel
    order = []

    async def attach_channel(room_id, channel_id, **kwargs):
        if channel_id == "voice":
            raise RuntimeError("microphone unavailable")
        return await attach(room_id, channel_id, **kwargs)

    async def close_room():
        await close()
        order.append("room")

    def channels(clients, key, audio):
        provider = MockAIProvider()
        monkeypatch.setattr(
            provider, "close", AsyncMock(side_effect=lambda: order.append("client"))
        )
        return WebSocketChannel("voice"), AIChannel("ai", provider=clients.own(provider))

    monkeypatch.setattr(kit, "attach_channel", attach_channel)
    monkeypatch.setattr(kit, "close", close_room)
    monkeypatch.setattr(demo, "RoomKit", lambda: kit)
    monkeypatch.setattr(demo, "LocalAudioBackend", lambda **kw: None)
    monkeypatch.setattr(demo, "build_channels", channels)
    with pytest.raises(RuntimeError, match="microphone unavailable"):
        await demo.main()
    assert order == ["room", "client"]


@pytest.mark.parametrize(
    ("name", "model", "client"),
    [
        ("OPENAI", "gpt-image-2", "OpenAIImage"),
        ("GEMINI", "gemini-nano-banana-2.1", "GeminiImage"),
        ("XAI", "grok-imagine-image-2.0", "XAIImage"),
        ("META", "muse-image-1.0", "MetaImage"),
        ("META", "muse-image-2.0", "MetaImage"),
        ("OPENROUTER", "google/gemini-3.1-flash-image", "OpenRouterImage"),
        ("AZURE_OPENAI", "paint", "AzureImage"),
    ],
)
async def test_image_factory_builds_native_clients_without_a_paid_request(
    name: str, model: str, client: str, monkeypatch: pytest.MonkeyPatch
) -> None:
    from media.images.image_generation import build_image_provider

    for vendor in ("OPENAI", "GEMINI", "META", "XAI", "OPENROUTER", "AZURE_OPENAI"):
        monkeypatch.delenv(f"{vendor}_API_KEY", raising=False)
    monkeypatch.setenv(f"{name}_API_KEY", "example")
    monkeypatch.setenv("AZURE_OPENAI_ENDPOINT", "https://example.openai.azure.com")
    monkeypatch.setenv("IMAGE_MODEL", model)
    images = build_image_provider()
    try:
        assert type(images).__module__.startswith("roomkit_providers.image.")
        assert type(images).__name__ == client
        assert images.model_name == model
    finally:
        await images.close()


async def test_muse_two_omits_the_first_models_refinement_setting(
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    import httpx2
    from media.images.image_generation import build_image_provider
    from roomkit.providers.ai import ProviderError
    from roomkit_providers.image.meta import MetaImage

    bodies = []

    def reply(request: httpx2.Request) -> httpx2.Response:
        bodies.append(json.loads(request.content))
        return httpx2.Response(403, json={"error": {"message": "test refusal"}})

    monkeypatch.setattr(
        "roomkit_providers.image.meta.MetaImage",
        lambda config: MetaImage(config, transport=httpx2.MockTransport(reply)),
    )
    for vendor in ("OPENAI", "GEMINI", "XAI"):
        monkeypatch.delenv(f"{vendor}_API_KEY", raising=False)
    monkeypatch.setenv("META_API_KEY", "example")
    monkeypatch.setenv("IMAGE_MODEL", "muse-image-2.0")
    images = build_image_provider()
    try:
        with pytest.raises(ProviderError):
            await images.generate("a fox")
        assert len(bodies) == 1
        assert "reasoning_strength" not in bodies[0]
    finally:
        await images.close()
