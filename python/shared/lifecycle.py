"""Shared signal handling and graceful shutdown for RoomKit examples."""

from __future__ import annotations

import asyncio
import logging
import signal
from collections.abc import Awaitable, Callable
from contextlib import AsyncExitStack

from roomkit import RoomKit

logger = logging.getLogger(__name__)


async def run_until_stopped(
    kit: RoomKit,
    *,
    cleanup: Callable[[], Awaitable[None]] | None = None,
) -> None:
    """Block until SIGINT/SIGTERM, then run *cleanup* and close *kit*.

    Typical usage at the end of an example's ``main()``::

        await run_until_stopped(kit, cleanup=my_teardown)
    """
    try:
        await wait_for_stop(cleanup=cleanup)
    finally:
        await kit.close()


async def wait_for_stop(*, cleanup: Callable[[], Awaitable[None]] | None = None) -> None:
    """Wait for a signal when the caller already owns the kit's cleanup."""
    async with AsyncExitStack() as stack:
        if cleanup is not None:
            stack.push_async_callback(cleanup)
        stop = asyncio.Event()
        loop = asyncio.get_running_loop()
        for sig in (signal.SIGINT, signal.SIGTERM):
            loop.add_signal_handler(sig, stop.set)
            stack.callback(loop.remove_signal_handler, sig)
        await stop.wait()
        logger.info("Stopping...")
