"""The examples use native decision clients and still run offline by default."""

from __future__ import annotations

import asyncio
import json
from contextlib import AsyncExitStack
from unittest.mock import AsyncMock

import pytest
from roomkit import YesNoQuestion

from shared.chat import ChatClients
from shared.decisions import hosted_classifier

pytest.importorskip("roomkit_providers")


@pytest.mark.parametrize("kind", ["jev", "system-one"])
async def test_decisions_reach_the_configured_server(
    kind: str, monkeypatch: pytest.MonkeyPatch
) -> None:
    from agents.classifier_judgments import make_classifier

    received = []

    async def reply(reader: asyncio.StreamReader, writer: asyncio.StreamWriter) -> None:
        try:
            head = (await reader.readuntil(b"\r\n\r\n")).split(b"\r\n")
            headers = dict(h.lower().split(b": ", 1) for h in head[1:] if h)
            body = await reader.readexactly(int(headers[b"content-length"]))
            received.append((head[0], json.loads(body)))
            data = json.dumps(
                {
                    "model": f"{kind}-test",
                    "usage": {"input_tokens": 7, "output_tokens": 0},
                    "answers": {"asks": {"type": "noul", "noul": 0.9}},
                }
            ).encode()
            writer.write(
                b"HTTP/1.1 200 OK\r\nContent-Type: application/json\r\nConnection: close\r\n"
                + f"Content-Length: {len(data)}\r\n\r\n".encode()
                + data
            )
            await writer.drain()
        finally:
            writer.close()
            await writer.wait_closed()

    monkeypatch.setenv("CLASSIFIER", kind)
    monkeypatch.setenv("NO_PROXY", "127.0.0.1")
    monkeypatch.setenv("no_proxy", "127.0.0.1")
    monkeypatch.setenv("TYPESAFE_API_KEY", "sample-key")
    monkeypatch.delenv("SYSTEM_ONE_API_KEY", raising=False)
    async with (
        await asyncio.start_server(reply, "127.0.0.1", 0) as server,
        AsyncExitStack() as stack,
    ):
        endpoint = f"http://127.0.0.1:{server.sockets[0].getsockname()[1]}"
        monkeypatch.setenv("TYPESAFE_BASE_URL", endpoint)
        monkeypatch.setenv("TYPESAFE_DEFAULT_MODEL", "jev-test")
        monkeypatch.setenv("SYSTEM_ONE_URL", endpoint)
        monkeypatch.setenv("SYSTEM_ONE_MODEL", "system-one-test")
        classifier = await make_classifier(ChatClients(stack, stack))
        stack.push_async_callback(classifier.close)
        assert type(classifier).__module__.startswith("roomkit_providers.classifiers.")
        answers = await classifier.classify("Help?", {"asks": YesNoQuestion("Is it a question?")})

    assert answers.yes("asks") == pytest.approx(0.9)
    assert len(received) == 1
    path, request = received[0]
    assert path == b"POST /v1/systemone HTTP/1.1"
    assert request["model"] == f"{kind}-test"


@pytest.mark.parametrize(
    ("kind", "variable"), [("openai", "OPENAI_BASE_URL"), ("gemini", "GOOGLE_GEMINI_BASE_URL")]
)
def test_decisions_never_bypass_a_custom_gateway(
    kind: str, variable: str, monkeypatch: pytest.MonkeyPatch
) -> None:
    monkeypatch.setenv(variable, "https://gateway.invalid")
    with pytest.raises(ValueError, match=variable):
        hosted_classifier(kind, ChatClients(AsyncExitStack(), AsyncExitStack()))


@pytest.mark.parametrize(
    "module", ["agents.classifier_judgments", "models.ai_router_local_or_hosted"]
)
async def test_failed_local_start_closes_the_managed_classifier(
    module: str, monkeypatch: pytest.MonkeyPatch
) -> None:
    from importlib import import_module

    from roomkit_providers.classifiers.llamacpp import LlamaCppClassifier

    start = AsyncMock(side_effect=RuntimeError("model unavailable"))
    close = AsyncMock()
    monkeypatch.setenv("CLASSIFIER", "llamacpp")
    monkeypatch.setenv("LLAMACPP_MODEL", "org/model:Q4")
    monkeypatch.setattr(LlamaCppClassifier, "start", start)
    monkeypatch.setattr(LlamaCppClassifier, "close", close)
    with pytest.raises(RuntimeError, match="model unavailable"):
        await import_module(module).main()
    start.assert_awaited_once()
    close.assert_awaited_once()
