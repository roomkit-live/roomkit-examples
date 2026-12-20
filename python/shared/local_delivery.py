"""A loopback HTTP endpoint for the messaging demos' small POST requests."""

from __future__ import annotations

import asyncio
from collections.abc import AsyncIterator, Callable
from contextlib import asynccontextmanager
from email.parser import BytesParser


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
