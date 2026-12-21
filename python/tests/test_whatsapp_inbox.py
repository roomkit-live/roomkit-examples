"""Test the public device and inbox flows without a WhatsApp account."""

from __future__ import annotations

import asyncio
import sys
from pathlib import Path
from unittest.mock import Mock

import pytest

pytest.importorskip("roomkit_providers.whatsapp.personal")

from messaging import whatsapp_inbox
from messaging.whatsapp import whatsapp_personal
from roomkit.models import InboundMessage, TextContent
from roomkit.sources import EmitCallback
from roomkit_providers.whatsapp.personal import WhatsAppDevice, WhatsAppPersonalSourceProvider


def test_pair_is_explicit_and_refuses_an_existing_session(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    start = Mock()
    monkeypatch.setattr(WhatsAppDevice, "pair", start)
    database = tmp_path / "old-session.db"
    database.write_bytes(b"keep")
    for args in ([str(tmp_path), "--pair"], [str(database), "--pair"], [str(tmp_path), "--listen"]):
        monkeypatch.setattr(sys, "argv", ["whatsapp_personal", *args])
        with pytest.raises(SystemExit):
            whatsapp_personal.main()
    assert database.read_bytes() == b"keep"
    start.assert_not_called()


def test_pair_handles_a_qr_and_exits_before_starting_the_inbox(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    link = Mock()
    link.poll.side_effect = ["qr", "linked"]
    link.qr_png.return_value = b"local test image"
    opened = Mock(return_value=True)
    monkeypatch.setattr(whatsapp_personal.webbrowser, "open", opened)
    monkeypatch.setattr(WhatsAppDevice, "pair", lambda device: link)
    monkeypatch.setattr(sys, "argv", ["whatsapp_personal", str(tmp_path), "--pair"])
    whatsapp_personal.main()
    opened.assert_called_once()
    assert opened.call_args.args[0].startswith("file:")
    link.close.assert_called_once()


@pytest.mark.parametrize("show_text", [False, True])
async def test_an_incoming_private_message_reaches_the_room(
    tmp_path: Path,
    monkeypatch: pytest.MonkeyPatch,
    capsys: pytest.CaptureFixture[str],
    show_text: bool,
) -> None:
    device = WhatsAppDevice(tmp_path)
    device.account = "12025550123"
    received = asyncio.Event()
    closed = asyncio.Event()

    async def start(source: WhatsAppPersonalSourceProvider, emit: EmitCallback) -> None:
        try:
            result = await emit(
                InboundMessage(
                    channel_id=source.channel_id,
                    sender_id="+12025550100",
                    content=TextContent(body="private content"),
                    metadata={"is_group": False, "push_name": "Test name"},
                )
            )
            assert not result.blocked
            received.set()
            await asyncio.Event().wait()
        finally:
            closed.set()

    monkeypatch.setattr(WhatsAppPersonalSourceProvider, "start", start)
    monkeypatch.setattr(whatsapp_inbox, "wait_for_stop", received.wait)
    await asyncio.wait_for(whatsapp_inbox.listen(device, show_text=show_text), 5)
    assert closed.is_set()
    output = capsys.readouterr().out
    assert "Received" in output
    assert ("private content" in output) is show_text
    assert "12025550100" not in output and "Test name" not in output
