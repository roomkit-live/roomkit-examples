"""Send through the catalogue example and the native provider on loopback."""

from __future__ import annotations

import asyncio
import json
from email.parser import BytesParser
from importlib.util import find_spec
from urllib.parse import parse_qs

import pytest
from roomkit import RoomKit


@pytest.mark.skipif(find_spec("roomkit_providers") is None, reason="requires --extra providers")
@pytest.mark.parametrize("accepted", [True, False])
async def test_elasticemail_delivery(
    accepted: bool, capsys: pytest.CaptureFixture[str], monkeypatch: pytest.MonkeyPatch
) -> None:
    from messaging.elasticemail import ElasticEmailConfig, send_email

    monkeypatch.setenv("NO_PROXY", "127.0.0.1")
    monkeypatch.setenv("no_proxy", "127.0.0.1")
    requests = []

    async def receive(reader: asyncio.StreamReader, writer: asyncio.StreamWriter) -> None:
        try:
            line = await reader.readline()
            headers = BytesParser().parsebytes(await reader.readuntil(b"\r\n\r\n"))
            body = await reader.readexactly(int(headers["Content-Length"]))
            requests.append((line, parse_qs(body.decode())))
            result = {"data": {"transactionid": "txn-example"}} if accepted else {"error": "Denied"}
            reply = json.dumps({"success": accepted, **result}).encode()
            writer.write(
                b"HTTP/1.1 200 OK\r\nConnection: close\r\n"
                + f"Content-Length: {len(reply)}\r\n\r\n".encode()
                + reply
            )
            await writer.drain()
        finally:
            writer.close()
            await writer.wait_closed()

    async with await asyncio.start_server(receive, "127.0.0.1", 0) as server:
        port = server.sockets[0].getsockname()[1]
        config = ElasticEmailConfig(
            api_key="offline-key",
            from_email="sender@example.com",
            base_url=f"http://127.0.0.1:{port}/send",
        )
        async with RoomKit() as kit:
            if accepted:
                await send_email(kit, config, "recipient@example.com")
            else:
                with pytest.raises(SystemExit) as error:
                    await send_email(kit, config, "recipient@example.com")
                assert error.value.code == 1

    ((line, form),) = requests
    assert line.startswith(b"POST /send ")
    assert form["from"] == ["sender@example.com"]
    assert form["to"] == ["recipient@example.com"]
    assert form["subject"] == ["Hello from RoomKit"]
    assert form["bodyText"] == ["This email was sent via Elastic Email!"]
    output = capsys.readouterr().out
    assert "Room history" in output
    assert "offline-key" not in output
    assert ("id=txn-example" if accepted else "FAILED") in output
