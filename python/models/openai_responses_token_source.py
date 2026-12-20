"""OpenAI's Responses API, its bearer token from a host's renewable source.

A host whose users sign in to their own account holds tokens that expire and
are renewed, not a key fixed at startup. Shows:
- OpenAIConfig(api="responses"): stateless, streamed requests to
  ``/responses`` (``store: false``), the answer's output items sent back
  within the tool loop, the calls released by the answer's terminal event only
- OpenAIConfig(token_source=...): an async callable asked before each request
  and each try, its token sent in place of the key (none is needed)
- a source that cannot give a token: the request is refused before it is sent,
  in the source's own words, and the provider never falls back to a key
- a failure that repeats a token: the token is replaced by ``[***]``

Runs without a key: a loopback server stands in for the endpoint.

Run with:
    uv run --locked --extra providers python -m models.openai_responses_token_source
"""

from __future__ import annotations

import asyncio
import json
from typing import Any

from roomkit import AIChannel, ChannelCategory, InboundMessage, RoomKit, TextContent
from roomkit.channels import WebSocketChannel
from roomkit.providers.ai import AIContext, AIMessage, AITool, ProviderError
from roomkit_providers.llm.openai import OpenAI, OpenAIConfig

from shared import setup_logging
from shared.local_delivery import direct_loopback

logger = setup_logging("openai_responses_token_source")

LOOKUP = AITool(
    name="lookup_order",
    description="Find an order by its number",
    parameters={"type": "object", "properties": {"order": {"type": "string"}}},
)


class Account:
    """The host's sign-in: a token renewed when it expires, or none once the
    user signed out."""

    def __init__(self) -> None:
        self.renewals = 0
        self.signed_in = True

    async def token(self) -> str:
        if not self.signed_in:
            raise ProviderError("the provider account must sign in again")
        self.renewals += 1
        return f"user-token-{self.renewals:04d}"


def stream(*events: dict[str, Any]) -> bytes:
    body = "".join(f"data: {json.dumps(event)}\n\n" for event in events)
    return body.encode()


def completed(*output: dict[str, Any]) -> dict[str, Any]:
    response = {"status": "completed", "model": "gpt-6.2-sol", "output": list(output)}
    return {"type": "response.completed", "response": response}


REASONING = {"type": "reasoning", "id": "rs_1", "summary": [], "encrypted_content": "opaque"}
CALL = {
    "type": "function_call",
    "id": "fc_1",
    "call_id": "call_1",
    "name": "lookup_order",
    "arguments": '{"order": "42"}',
}
SAID = {
    "type": "message",
    "role": "assistant",
    "content": [{"type": "output_text", "text": "Order 42 shipped today."}],
}


async def endpoint(reader: asyncio.StreamReader, writer: asyncio.StreamWriter) -> None:
    """Serve a single Responses request from the example client."""
    try:
        request = await reader.readuntil(b"\r\n\r\n")
        line, *fields = request.decode("ascii").strip().split("\r\n")
        headers = {
            key.lower(): value.strip() for key, _, value in (h.partition(":") for h in fields)
        }
        size = int(headers["content-length"])
        if line != "POST /v1/responses HTTP/1.1" or not 0 < size <= 65536:
            return
        body = json.loads(await reader.readexactly(size))
        token = headers["authorization"].removeprefix("Bearer ")
        data = answer(body, token)
        writer.write(
            b"HTTP/1.1 200 OK\r\nContent-Type: text/event-stream\r\n"
            + f"Content-Length: {len(data)}\r\nConnection: close\r\n\r\n".encode()
            + data
        )
        await writer.drain()
    finally:
        writer.close()
        await writer.wait_closed()


def answer(body: dict[str, Any], token: str) -> bytes:
    """Ask for a tool result, return an answer or simulate an expired token."""
    logger.info(
        "%s with the token ending %s, store=%s, %d input item(s)",
        "/v1/responses",
        token[-4:],
        body["store"],
        len(body["input"]),
    )
    if body["input"][-1].get("type") == "function_call_output":
        return stream({"type": "response.output_text.delta", "delta": "Order 42 "}, completed(SAID))
    if "expired" in body["input"][-1].get("content", ""):
        error = {"code": "invalid_token", "message": f"token {token} has expired"}
        return stream({"type": "response.failed", "response": {"status": "failed", "error": error}})
    return stream(completed(REASONING, CALL))


async def lookup(name: str, arguments: dict[str, Any]) -> str:
    return json.dumps({"order": arguments.get("order"), "status": "shipped"})


async def main() -> None:
    async with await asyncio.start_server(endpoint, "127.0.0.1", 0) as server:
        await demonstrate(f"http://127.0.0.1:{server.sockets[0].getsockname()[1]}/v1")


async def demonstrate(base_url: str) -> None:
    account = Account()
    config = OpenAIConfig(
        model="gpt-6.2-sol",
        base_url=base_url,
        api="responses",
        token_source=account.token,
        reasoning_effort="low",
    )
    with direct_loopback():
        provider = OpenAI(config)
    try:
        await run_turn(provider, account)
    finally:
        await provider.close()
    logger.info("The source gave %d token(s)", account.renewals)


async def run_turn(provider: OpenAI, account: Account) -> None:
    async with RoomKit() as kit:
        kit.register_channel(WebSocketChannel("ws"))
        kit.register_channel(AIChannel("ai", provider=provider, tool_handler=lookup))
        await kit.create_room(room_id="support")
        await kit.attach_channel("support", "ws")
        await kit.attach_channel(
            "support",
            "ai",
            category=ChannelCategory.INTELLIGENCE,
            metadata={"tools": [LOOKUP.model_dump()]},
        )
        # Two requests, each with a token of its own: the call, then the answer.
        result = await kit.process_inbound(
            InboundMessage(channel_id="ws", sender_id="user", content=TextContent(body="Order 42?"))
        )
        if result.error is not None:
            raise RuntimeError(f"The AI call failed: {result.error}")
        for event in await kit.store.list_events("support"):
            if isinstance(event.content, TextContent) and event.source.channel_id == "ai":
                logger.info("The assistant said: %s", event.content.body)

    context = AIContext(messages=[AIMessage(role="user", content="Say expired")])
    try:
        await provider.generate(context)
    except ProviderError as exc:
        if "invalid_token" not in str(exc) or "[***]" not in str(exc):
            raise
        logger.info("A failure that repeated the token: %s", exc)
    else:
        raise RuntimeError("The expired token was accepted")

    account.signed_in = False
    try:
        await provider.generate(context)
    except ProviderError as exc:
        if not exc.before_request or "must sign in again" not in str(exc):
            raise
        logger.info("Signed out, nothing sent (before_request=%s): %s", exc.before_request, exc)
    else:
        raise RuntimeError("The signed-out request was accepted")


if __name__ == "__main__":
    asyncio.run(main())
