"""The webhook demo stays offline unless explicitly asked to send."""

from __future__ import annotations

from importlib.util import find_spec
from unittest.mock import AsyncMock

import pytest

pytestmark = pytest.mark.skipif(
    find_spec("roomkit_providers") is None, reason="requires --extra providers"
)


async def test_webhook_records_without_permission_to_send(
    monkeypatch: pytest.MonkeyPatch, capsys: pytest.CaptureFixture[str]
) -> None:
    from messaging import http_webhook as demo

    monkeypatch.setenv("HTTP_WEBHOOK_URL", "http://127.0.0.1/")
    send = AsyncMock()
    monkeypatch.setattr(demo.WebhookHTTP, "send", send)
    await demo.main()
    send.assert_not_awaited()
    output = capsys.readouterr().out
    assert "Parsed inbound from user-123: Hello from HTTP!" in output
    assert output.count("HTTP send to=user-123: Thanks, we received your message.") == 1


async def test_webhook_sends_one_reply_when_requested(monkeypatch: pytest.MonkeyPatch) -> None:
    from messaging import http_webhook as demo
    from roomkit import ProviderResult

    monkeypatch.setenv("HTTP_WEBHOOK_URL", "https://93.184.216.34/hook")
    monkeypatch.setenv("HTTP_WEBHOOK_SECRET", "example-only")
    send = AsyncMock(return_value=ProviderResult(success=True))
    monkeypatch.setattr(demo.WebhookHTTP, "send", send)
    await demo.main(send=True)
    send.assert_awaited_once()
    args = send.await_args
    assert args.args[0].content.body == "Thanks, we received your message."
    assert args.kwargs.get("to") == "user-123" or args.args[1:] == ("user-123",)
