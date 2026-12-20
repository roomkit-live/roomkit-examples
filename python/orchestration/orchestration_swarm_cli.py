"""Interactive swarm orchestration with specialist agents.

Demonstrates ``Swarm`` with real LLM agents and CLI. Three specialist
agents handle different aspects of a customer conversation. Any agent
can hand off to any other — the AI decides when a topic change requires
a different specialist.

    Human → Sales ↔ Support ↔ Billing → Human

Requires ``ANTHROPIC_API_KEY`` environment variable.

Run with:
    ANTHROPIC_API_KEY=sk-... uv run --locked --extra providers python -m orchestration.orchestration_swarm_cli

Set ``CONSOLE=1`` for the branded console mode (startup banner, progressive
Markdown, styled tool activity)::

    CONSOLE=1 ANTHROPIC_API_KEY=sk-... uv run --locked --extra console --extra providers python -m orchestration.orchestration_swarm_cli
"""

from __future__ import annotations

import asyncio
import logging
import os
from contextlib import AsyncExitStack

from roomkit import (
    Agent,
    CLIChannel,
    HookExecution,
    HookTrigger,
    RoomContext,
    RoomEvent,
    RoomKit,
    Swarm,
    get_conversation_state,
)
from roomkit.memory import SlidingWindowMemory
from roomkit.orchestration import HandoffMemoryProvider
from roomkit_providers.llm.anthropic import Anthropic, AnthropicConfig

from shared import console_enabled, require_env, setup_logging

setup_logging("swarm_cli")
logging.getLogger("roomkit").setLevel(logging.WARNING)


async def main() -> None:
    env = require_env("ANTHROPIC_API_KEY")

    haiku_config = AnthropicConfig(
        base_url=os.getenv("ANTHROPIC_BASE_URL") or None,
        api_key=env["ANTHROPIC_API_KEY"],
        model="claude-haiku-5-5",
    )

    async with AsyncExitStack() as stack:

        def client() -> Anthropic:
            provider = Anthropic(haiku_config)
            stack.push_async_callback(provider.close)
            return provider

        # --- Three specialist agents ---------------------------------------------

        sales = Agent(
            "agent-sales",
            provider=client(),
            role="Sales agent",
            description="Handles product inquiries, pricing, and upselling",
            system_prompt=(
                "You are a sales agent. Help customers with product information "
                "and pricing. If the customer has a technical issue, hand off to "
                "support. If they have a billing question, hand off to billing."
            ),
            memory=HandoffMemoryProvider(SlidingWindowMemory(max_events=50)),
        )

        support = Agent(
            "agent-support",
            provider=client(),
            role="Support agent",
            description="Handles technical issues and troubleshooting",
            system_prompt=(
                "You are a technical support agent. Help customers troubleshoot "
                "issues. If the issue is billing-related, hand off to billing. "
                "If they want to purchase something, hand off to sales."
            ),
            memory=HandoffMemoryProvider(SlidingWindowMemory(max_events=50)),
        )

        billing = Agent(
            "agent-billing",
            provider=client(),
            role="Billing agent",
            description="Handles billing, invoices, and payment issues",
            system_prompt=(
                "You are a billing agent. Help customers with invoices, payments, "
                "and account charges. If they have a technical issue, hand off to "
                "support. If they want to buy more, hand off to sales."
            ),
            memory=HandoffMemoryProvider(SlidingWindowMemory(max_events=50)),
        )

        # --- Swarm setup ---------------------------------------------------------

        kit = RoomKit(
            orchestration=Swarm(
                agents=[sales, support, billing],
                entry="agent-sales",
            ),
        )

        stack.push_async_callback(kit.close)

        # --- Observability hooks -------------------------------------------------

        @kit.hook(HookTrigger.ON_HANDOFF, execution=HookExecution.ASYNC)
        async def on_handoff(event: RoomEvent, ctx: RoomContext) -> None:
            room = await kit.get_room(event.room_id)
            state = get_conversation_state(room)
            print(f"\n\033[35m[handoff] Active agent: {state.active_agent_id}\033[0m")

        cli = CLIChannel("cli", console=console_enabled())
        kit.register_channel(cli)

        await kit.create_room(room_id="swarm-room")
        await kit.attach_channel("swarm-room", "cli")

        await cli.run(
            kit,
            room_id="swarm-room",
            welcome=(
                "=== Swarm Orchestration ===\n"
                "Chat with the sales agent. It can hand off to support or billing.\n"
                "Type 'quit' to exit.\n"
            ),
        )

        room = await kit.get_room("swarm-room")
        state = get_conversation_state(room)
        print(f"\nFinal state: active={state.active_agent_id}, handoffs={state.handoff_count}")


if __name__ == "__main__":
    try:
        asyncio.run(main())
    except KeyboardInterrupt:
        pass
