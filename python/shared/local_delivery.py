"""A loopback HTTP endpoint for the messaging demos' small POST requests."""

from __future__ import annotations

import asyncio
import os
from collections.abc import AsyncIterator, Callable, Iterator
from contextlib import asynccontextmanager, contextmanager
from email.parser import BytesParser


@contextmanager
def direct_loopback() -> Iterator[None]:
    """Build a local client without routing its requests through an HTTP proxy.

    Native clients read the environment at construction. Keep this synchronous
    so that no other coroutine observes the change.
    """
    saved = {key: os.environ.get(key) for key in ("NO_PROXY", "no_proxy")}
    try:
        for key, value in saved.items():
            os.environ[key] = f"{value},127.0.0.1" if value else "127.0.0.1"
        yield
    finally:
        for key, value in saved.items():
            if value is None:
                os.environ.pop(key, None)
            else:
                os.environ[key] = value


@asynccontextmanager
async def local_delivery(reply_for: Callable[[bytes, bytes], bytes | None]) -> AsyncIterator[str]:
    """Run a simulated vendor on an ephemeral port and yield its base URL."""

    async def respond(reader: asyncio.StreamReader, writer: asyncio.StreamWriter) -> None:
        try:
            async with asyncio.timeout(5):
                method, path, _ = (await reader.readline()).split()
                headers = BytesParser().parsebytes(await reader.readuntil(b"\r\n\r\n"))
                size = int(headers.get("Content-Length", "0"))
                if method != b"POST" or not 0 < size <= 65536:
                    return
                body = await reader.readexactly(size)
                reply = reply_for(path, body)
                if reply is None:
                    return
                writer.write(
                    b"HTTP/1.1 200 OK\r\nContent-Type: application/json\r\nConnection: close\r\n"
                    + f"Content-Length: {len(reply)}\r\n\r\n".encode()
                    + reply
                )
                await writer.drain()
        finally:
            writer.close()
            await writer.wait_closed()

    async with await asyncio.start_server(respond, "127.0.0.1", 0) as server:
        yield f"http://127.0.0.1:{server.sockets[0].getsockname()[1]}"
