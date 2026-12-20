"""Check the example against the installed catalogs and two local model listings."""

from __future__ import annotations

import asyncio
from functools import partial
from importlib import import_module
from importlib.util import find_spec
from unittest.mock import AsyncMock

import pytest

pytestmark = pytest.mark.skipif(
    find_spec("roomkit_providers") is None, reason="requires --extra providers"
)


async def test_model_catalogs_without_keys(
    monkeypatch: pytest.MonkeyPatch, capsys: pytest.CaptureFixture[str]
) -> None:
    from models import list_models as demo

    for key in ("OPENAI_API_KEY", "OPENROUTER_API_KEY"):
        monkeypatch.delenv(key, raising=False)
    live = AsyncMock()
    for provider in demo.CURATED_PROVIDERS.values():
        monkeypatch.setattr(provider, "list_models", live)
    await demo.main()
    live.assert_not_awaited()

    output = capsys.readouterr().out
    assert len(demo.CURATED_PROVIDERS) == 14
    for label in demo.CURATED_PROVIDERS:
        module = import_module(f"roomkit_providers.llm.{label.lower()}")
        provider = getattr(module, "XAI" if label == "xAI" else label)
        assert provider is demo.CURATED_PROVIDERS[label]
        models = provider.available_models()
        assert f"{label} — {len(models)} curated models" in output
        for entry in models:
            assert demo._format(entry) in output
    assert output.count("rates verified") == 3


@pytest.mark.parametrize(
    ("case", "expected"),
    [
        ("missing", "no published rate in this catalog"),
        ("unpriced", "no published rate in this catalog"),
        ("free", "$0.000000 USD"),
        ("priced", "$0.073446 USD"),
    ],
)
def test_turn_estimates(
    monkeypatch: pytest.MonkeyPatch, capsys: pytest.CaptureFixture[str], case: str, expected: str
) -> None:
    from models import list_models as demo
    from roomkit.providers.ai import ModelInfo, ModelPricing

    price = None
    if case in {"free", "priced"}:
        # The priced turn costs (12,693 * 2 + 20 * 3 + 48,000 * 1) per million.
        price = ModelPricing(
            input_per_million=2 if case == "priced" else 0,
            output_per_million=3 if case == "priced" else 0,
            cache_read_per_million=1 if case == "priced" else 0,
            verified="2026-01-01",
        )
    entries = [] if case == "missing" else [ModelInfo(id="gemini-3.8-flash", pricing=price)]
    monkeypatch.setattr(demo.Gemini, "available_models", lambda: entries)
    demo.show_what_a_turn_costs()
    output = capsys.readouterr().out
    estimate = next(line for line in output.splitlines() if "gemini-3.8-flash" in line)
    assert expected in estimate
    assert output.count("rates verified") == (3 if price is not None else 2)


@pytest.mark.parametrize("label", ["OpenAI", "OpenRouter"])
@pytest.mark.parametrize("status", [200, 403])
async def test_live_model_listing(
    label: str, status: int, monkeypatch: pytest.MonkeyPatch, capsys: pytest.CaptureFixture[str]
) -> None:
    from models import list_models as demo
    from roomkit.providers.ai import ProviderError

    paths = []

    async def models(reader: asyncio.StreamReader, writer: asyncio.StreamWriter) -> None:
        try:
            request = await reader.readuntil(b"\r\n\r\n")
            paths.append(request.split(b"\r\n", 1)[0])
            body = (
                b'{"data":[{"id":"local-only","name":"Local","object":"model"}]}'
                if status == 200
                else b'{"error":{"message":"Access denied"}}'
            )
            headers = (
                f"HTTP/1.1 {status} Test\r\nContent-Type: application/json\r\n"
                f"Content-Length: {len(body)}\r\nConnection: close\r\n\r\n"
            )
            writer.write(headers.encode() + body)
            await writer.drain()
        finally:
            writer.close()
            await writer.wait_closed()

    monkeypatch.setenv(f"{label.upper()}_API_KEY", "local-test-key")
    monkeypatch.setenv("NO_PROXY", "127.0.0.1")
    monkeypatch.setenv("no_proxy", "127.0.0.1")
    config_name = f"{label}Config"
    close = AsyncMock()
    monkeypatch.setattr(demo.CURATED_PROVIDERS[label], "close", close)
    show = getattr(demo, f"show_live_{label.lower()}")
    async with await asyncio.start_server(models, "127.0.0.1", 0) as server:
        port = server.sockets[0].getsockname()[1]
        base_url = f"http://127.0.0.1:{port}/v1"
        if label == "OpenAI":
            monkeypatch.setenv("OPENAI_BASE_URL", base_url)
        else:
            config = partial(getattr(demo, config_name), base_url=base_url)
            monkeypatch.setattr(demo, config_name, config)
        if status == 403:
            with pytest.raises(ProviderError):
                await asyncio.wait_for(show(), 5)
        else:
            await asyncio.wait_for(show(), 5)
    close.assert_awaited_once()
    assert paths == [b"GET /v1/models HTTP/1.1"]
    output = capsys.readouterr().out
    assert "local-test-key" not in output
    if status == 200:
        assert f"{label} live" in output
        assert "local-only" in output
