"""Exercise chat ownership independently of optional vendor packages."""

from __future__ import annotations

import asyncio
from unittest.mock import AsyncMock

import pytest
from roomkit.providers.ai import MockAIProvider

from shared.chat import ChatClients, check_google_route, run_with_client, with_chat_clients
from shared.lifecycle import run_until_stopped, wait_for_stop


async def test_concurrent_runs_release_only_their_own_clients() -> None:
    first, second = AsyncMock(spec=MockAIProvider), AsyncMock(spec=MockAIProvider)
    ready = asyncio.Event()
    stop = asyncio.Event()

    @with_chat_clients
    async def run(clients: ChatClients, provider: MockAIProvider) -> None:
        assert clients.own(provider) is clients.own(provider)
        if provider is first:
            ready.set()
            await stop.wait()

    task = asyncio.create_task(run(first))
    await asyncio.wait_for(ready.wait(), timeout=5)
    try:
        await run(second)
        second.close.assert_awaited_once()
        first.close.assert_not_awaited()
    finally:
        task.cancel()
        with pytest.raises(asyncio.CancelledError):
            await task
    first.close.assert_awaited_once()


async def test_cleanup_continues_after_a_client_fails_to_close() -> None:
    first, second = AsyncMock(spec=MockAIProvider), AsyncMock(spec=MockAIProvider)
    second.close.side_effect = RuntimeError("failed to close")

    @with_chat_clients
    async def run(clients: ChatClients) -> None:
        clients.own(first)
        clients.own(second)

    with pytest.raises(RuntimeError, match="failed to close"):
        await run()
    first.close.assert_awaited_once()
    second.close.assert_awaited_once()


async def test_cli_closes_the_live_client_on_error_and_accepts_no_client() -> None:
    provider = AsyncMock(spec=MockAIProvider)
    work = AsyncMock(side_effect=RuntimeError("failed to run"))
    with pytest.raises(RuntimeError, match="failed to run"):
        await run_with_client(provider, work())
    provider.close.assert_awaited_once()
    assert await run_with_client(None, asyncio.sleep(0, result=7)) == 7


def test_google_routing(monkeypatch: pytest.MonkeyPatch) -> None:
    monkeypatch.delenv("GOOGLE_GENAI_USE_ENTERPRISE", raising=False)
    monkeypatch.delenv("GOOGLE_VERTEX_BASE_URL", raising=False)
    monkeypatch.delenv("GOOGLE_GEMINI_BASE_URL", raising=False)
    monkeypatch.setenv("GOOGLE_GENAI_USE_VERTEXAI", "true")
    check_google_route(vertex=True)
    with pytest.raises(ValueError, match="GOOGLE_GENAI_USE_VERTEXAI"):
        check_google_route()
    monkeypatch.setenv("GOOGLE_GENAI_USE_ENTERPRISE", "false")
    check_google_route()
    for vertex, name in ((True, "GOOGLE_VERTEX_BASE_URL"), (False, "GOOGLE_GEMINI_BASE_URL")):
        monkeypatch.setenv(name, "https://private.invalid")
        with pytest.raises(ValueError, match=name) as exc:
            check_google_route(vertex=vertex)
        assert "private.invalid" not in str(exc.value)


@pytest.mark.parametrize("failed", [True, False])
async def test_voice_shutdown_always_closes_the_kit(
    monkeypatch: pytest.MonkeyPatch, failed: bool
) -> None:
    kit = AsyncMock()
    cleanup = AsyncMock(side_effect=RuntimeError("console failed") if failed else None)
    loop = asyncio.get_running_loop()
    monkeypatch.setattr(loop, "add_signal_handler", lambda *_: None)
    monkeypatch.setattr(loop, "remove_signal_handler", lambda *_: True)
    task = asyncio.create_task(run_until_stopped(kit, cleanup=cleanup))
    await asyncio.sleep(0)
    task.cancel()
    with pytest.raises(RuntimeError if failed else asyncio.CancelledError):
        await task
    cleanup.assert_awaited_once()
    kit.close.assert_awaited_once()


async def test_voice_session_stops_before_releasing_clients(
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    order = []
    loop = asyncio.get_running_loop()
    monkeypatch.setattr(loop, "add_signal_handler", lambda _, stop: loop.call_soon(stop))
    monkeypatch.setattr(loop, "remove_signal_handler", lambda _: True)

    @with_chat_clients
    async def voice(clients: ChatClients) -> None:
        early = AsyncMock(spec=MockAIProvider)
        early.close.side_effect = lambda: order.append("early")
        clients.own(early)
        room = AsyncMock()
        room.close.side_effect = lambda: order.append("room")
        clients.close_kit_first(room)
        late = AsyncMock(spec=MockAIProvider)
        late.close.side_effect = lambda: order.append("late")
        clients.own(late)
        await wait_for_stop(cleanup=AsyncMock(side_effect=lambda: order.append("console")))

    await voice()
    assert order == ["console", "room", "late", "early"]


@pytest.mark.parametrize("setup_fails", [False, True])
async def test_webcam_assistant_closes_vision(
    monkeypatch: pytest.MonkeyPatch, setup_fails: bool
) -> None:
    pytest.importorskip("roomkit_providers")
    pytest.importorskip("roomkit_tools")
    from media.video import webcam_assistant as demo
    from roomkit.video.vision import MockVisionProvider

    vision = MockVisionProvider()
    close = AsyncMock()
    monkeypatch.setattr(vision, "close", close)
    monkeypatch.setattr(demo, "require_env", lambda *names: dict.fromkeys(names, "offline"))
    monkeypatch.setattr(demo, "OpenAIVision", lambda config: vision)
    monkeypatch.setattr("builtins.input", lambda *_: "quit")

    def chat(config: object) -> MockAIProvider:
        if setup_fails:
            raise RuntimeError("chat setup failed")
        return MockAIProvider()

    monkeypatch.setattr(demo, "Anthropic", chat)
    if setup_fails:
        with pytest.raises(RuntimeError, match="chat setup failed"):
            await demo.main()
    else:
        await demo.main()
    close.assert_awaited_once_with()
