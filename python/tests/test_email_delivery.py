"""Send through both catalogue examples and native providers on loopback."""

from __future__ import annotations

import asyncio
import json
from collections.abc import Awaitable, Callable
from email.message import Message
from email.parser import BytesParser
from importlib.util import find_spec
from urllib.parse import parse_qs

import pytest
from roomkit import RoomKit

pytestmark = [
    pytest.mark.skipif(find_spec("roomkit_providers") is None, reason="requires --extra providers"),
    pytest.mark.parametrize("accepted", [True, False]),
]


@pytest.fixture(autouse=True)
def no_proxy(monkeypatch: pytest.MonkeyPatch) -> None:
    monkeypatch.setenv("NO_PROXY", "*")
    monkeypatch.setenv("no_proxy", "*")


async def test_sendgrid(accepted: bool, capsys: pytest.CaptureFixture[str]) -> None:
    from messaging.sendgrid import SendGridConfig, send_email

    headers, body = await _deliver(
        SendGridConfig,
        send_email,
        accepted,
        capsys,
        status=b"202 Accepted" if accepted else b"400 Bad Request",
        identifier=b"X-Message-Id: txn-example\r\n" if accepted else b"",
        reply=b"" if accepted else b'{"errors":[{"message":"Denied"}]}',
    )
    assert headers["Authorization"] == "Bearer offline-key"
    message = json.loads(body)
    assert message["from"]["email"] == "sender@example.com"
    assert message["personalizations"] == [{"to": [{"email": "recipient@example.com"}]}]
    assert message["subject"] == "Hello from RoomKit"
    assert message["content"] == [
        {"type": "text/plain", "value": "This email was sent via SendGrid!"}
    ]


async def test_elasticemail(accepted: bool, capsys: pytest.CaptureFixture[str]) -> None:
    from messaging.elasticemail import ElasticEmailConfig, send_email

    result = {"data": {"transactionid": "txn-example"}} if accepted else {"error": "Denied"}
    _, body = await _deliver(
        ElasticEmailConfig,
        send_email,
        accepted,
        capsys,
        status=b"200 OK",
        reply=json.dumps({"success": accepted, **result}).encode(),
    )
    form = parse_qs(body.decode())
    assert form["from"] == ["sender@example.com"]
    assert form["to"] == ["recipient@example.com"]
    assert form["subject"] == ["Hello from RoomKit"]
    assert form["bodyText"] == ["This email was sent via Elastic Email!"]


async def _deliver[Config](
    config_type: Callable[..., Config],
    send: Callable[[RoomKit, Config, str], Awaitable[None]],
    accepted: bool,
    capsys: pytest.CaptureFixture[str],
    *,
    status: bytes,
    reply: bytes,
    identifier: bytes = b"",
) -> tuple[Message, bytes]:
    requests = []

    async def receive(reader: asyncio.StreamReader, writer: asyncio.StreamWriter) -> None:
        try:
            line = await reader.readline()
            headers = BytesParser().parsebytes(await reader.readuntil(b"\r\n\r\n"))
            body = await reader.readexactly(int(headers["Content-Length"]))
            requests.append((line, headers, body))
            writer.write(
                b"HTTP/1.1 "
                + status
                + b"\r\nConnection: close\r\n"
                + identifier
                + f"Content-Length: {len(reply)}\r\n\r\n".encode()
                + reply
            )
            await writer.drain()
        finally:
            writer.close()
            await writer.wait_closed()

    async with await asyncio.start_server(receive, "127.0.0.1", 0) as server:
        config = config_type(
            api_key="offline-key",
            from_email="sender@example.com",
            base_url=f"http://127.0.0.1:{server.sockets[0].getsockname()[1]}/send",
        )
        async with RoomKit() as kit:
            if accepted:
                await send(kit, config, "recipient@example.com")
            else:
                with pytest.raises(SystemExit) as error:
                    await send(kit, config, "recipient@example.com")
                assert error.value.code == 1

    ((line, headers, body),) = requests
    assert line.startswith(b"POST /send ")
    output = capsys.readouterr().out
    assert "Room history" in output
    assert "offline-key" not in output
    assert ("id=txn-example" if accepted else "FAILED") in output
    return headers, body
