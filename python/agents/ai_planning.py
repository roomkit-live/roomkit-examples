"""AI Planning — structured task tracking with plan_tasks tool.

When ``enable_planning=True``, AIChannel exposes a ``plan_tasks`` tool
that lets the AI create and update structured task lists. The current
plan rides every turn's input, after the user's words, so the AI always
knows where it left off.

Run with:
    ANTHROPIC_API_KEY=sk-... uv run --locked --extra providers python -m agents.ai_planning
"""

from __future__ import annotations

import asyncio
import os

from roomkit import (
    AIChannel,
    ChannelCategory,
    CLIChannel,
    HookTrigger,
    RoomKit,
)
from roomkit_providers.llm.anthropic import Anthropic, AnthropicConfig

from shared import log_tool_call, require_env
from shared.chat import ChatClients, with_chat_clients


@with_chat_clients
async def main(clients: ChatClients) -> None:
    env = require_env("ANTHROPIC_API_KEY")

    async with RoomKit() as kit:
        cli = CLIChannel("cli")
        ai = AIChannel(
            "ai-assistant",
            provider=clients.own(
                Anthropic(
                    AnthropicConfig(
                        base_url=os.getenv("ANTHROPIC_BASE_URL") or None,
                        api_key=env["ANTHROPIC_API_KEY"],
                        model="claude-opus-5",
                    )
                )
            ),
            system_prompt=(
                "You are a project planning assistant.\n"
                "When the user asks you to work on something with multiple steps, "
                "you MUST call the plan_tasks tool to create a structured plan. "
                "Do NOT describe the plan in text — always use the tool. "
                "Update the plan as you make progress by calling plan_tasks again "
                "with updated statuses (in_progress, completed)."
            ),
            enable_planning=True,
        )

        kit.register_channel(cli)
        kit.register_channel(ai)

        @kit.hook(HookTrigger.ON_TOOL_CALL)
        async def show_tool_call(event, _ctx):
            return log_tool_call(event, tool_names=["plan_tasks"], label="plan")

        await kit.create_room(room_id="planning-room")
        await kit.attach_channel("planning-room", "cli")
        await kit.attach_channel(
            "planning-room", "ai-assistant", category=ChannelCategory.INTELLIGENCE
        )

        await cli.run(
            kit,
            room_id="planning-room",
            welcome=(
                "\nPlanning demo — the AI can create and update task plans.\n"
                'Try: "Plan how to build a REST API with authentication"\n'
            ),
        )


if __name__ == "__main__":
    asyncio.run(main())
