"""Exercise Telegram delivery and the read-only demo against local Bot API endpoints."""

from __future__ import annotations

import os
from collections.abc import Iterator
from importlib.util import find_spec

import pytest

pytestmark = pytest.mark.skipif(
    find_spec("roomkit_providers") is None, reason="requires --extra providers"
)


@pytest.fixture(autouse=True)
def closed_proxy(monkeypatch: pytest.MonkeyPatch) -> Iterator[None]:
    for name in ("NO_PROXY", "no_proxy"):
        monkeypatch.delenv(name, raising=False)
    for name in ("HTTP_PROXY", "http_proxy"):
        monkeypatch.setenv(name, "http://127.0.0.1:1")
    yield
    assert "NO_PROXY" not in os.environ and "no_proxy" not in os.environ


async def test_edit_and_delete_by_accepted_ids(capsys: pytest.CaptureFixture[str]) -> None:
    from messaging import edit_delete_by_platform_id as demo

    await demo.main()
    output = capsys.readouterr().out.splitlines()
    assert [line.strip() for line in output if line.startswith("   Telegram ")] == [
        "Telegram sendMessage chat=4242 length=6 id=100",
        "Telegram editMessageText chat=4242 id=100 text='Hi!'",
        "Telegram sendMessage chat=4242 length=34 id=101",
        "Telegram sendPhoto chat=4242 id=102",
        "Telegram sendMessage chat=4242 length=43 id=103",
        "Telegram deleteMessages chat=4242 ids=[101, 102]",
    ]
    assert "   kept: 100" in output
    assert "   web client: delete DeleteContent" in output


async def test_parse_webhooks_and_read_bot_offline(
    monkeypatch: pytest.MonkeyPatch, capsys: pytest.CaptureFixture[str]
) -> None:
    from messaging import telegram_bot as demo

    monkeypatch.delenv("TELEGRAM_BOT_TOKEN", raising=False)
    monkeypatch.setenv("TELEGRAM_WEBHOOK_URL", "https://example.invalid/hook")
    monkeypatch.setenv("TELEGRAM_FILE_ID", "unused")
    await demo.main(offline=True)
    output = capsys.readouterr().out
    assert "getMe -> @demo_bot (id=42)" in output
    assert "Hello from Telegram!" in output
    assert "media_type=voice" in output
    assert output.count("Processed: blocked=False") == 2
    assert "Button press: data='approve:7f3a'" in output
    assert "Group message addressed to the bot: True" in output
    assert "setWebhook" not in output and "getFile" not in output
