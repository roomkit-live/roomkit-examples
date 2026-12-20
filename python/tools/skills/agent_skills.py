"""Agent Skills — give AI channels specialized knowledge packages.

Demonstrates how to use the Agent Skills standard (https://agentskills.io)
with AIChannel. When skills are registered, RoomKit automatically provides
the AI with tools to activate skills and read their references. The AI
decides when to use them based on the conversation.

Uses CLIChannel for interactive exploration. Try asking:
  - "Review this function: def get_user(id): return db.query(f'SELECT * FROM users WHERE id={id}')"
  - "Write tests for a function that validates email addresses"

Then ask a follow-up in the same skill's area and watch the tool log: an
activation lasts for the conversation, so the first activate_skill returns the
skill's full instructions and any later one returns a short ack — the body has
moved into the system prompt, where each turn's rebuild carries it for free.

Run with:
    ANTHROPIC_API_KEY=sk-... uv run --locked --extra providers python -m tools.skills.agent_skills
"""

from __future__ import annotations

import asyncio
import os
from pathlib import Path

from roomkit import (
    AIChannel,
    ChannelCategory,
    CLIChannel,
    HookTrigger,
    RoomKit,
)
from roomkit.skills import SkillRegistry
from roomkit_providers.llm.anthropic import Anthropic, AnthropicConfig

from shared import log_tool_call, require_env
from shared.chat import ChatClients, with_chat_clients

SKILLS_DIR = Path(__file__).resolve().parent / "resources"


@with_chat_clients
async def main(clients: ChatClients) -> None:
    env = require_env("ANTHROPIC_API_KEY")

    # --- Discover skills from tools/skills/resources/ ---
    registry = SkillRegistry()
    count = registry.discover(SKILLS_DIR)
    print(f"Discovered {count} skills:")
    for meta in registry.all_metadata():
        print(f"  - {meta.name}: {meta.description}")

    # --- Set up RoomKit ---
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
                        max_tokens=4096,  # the default 1024 cuts long answers off mid-sentence
                    )
                )
            ),
            system_prompt=(
                "You are a senior Python developer assistant.\n"
                "You have access to Agent Skills. When the user asks for code "
                "review or writing tests, activate the relevant skill first and "
                "read its references before answering."
            ),
            skills=registry,
        )

        kit.register_channel(cli)
        kit.register_channel(ai)

        # Show skill tool invocations in the terminal
        @kit.hook(HookTrigger.ON_TOOL_CALL)
        async def show_tool_call(event, _ctx):
            return log_tool_call(event, label="skill")

        await kit.create_room(room_id="skills-room")
        await kit.attach_channel("skills-room", "cli")
        await kit.attach_channel(
            "skills-room", "ai-assistant", category=ChannelCategory.INTELLIGENCE
        )

        await cli.run(
            kit,
            room_id="skills-room",
            welcome=(
                "\nSkills demo — the AI has access to: "
                + ", ".join(registry.skill_names)
                + "\nType a request and watch the AI use skill tools.\n"
            ),
        )


if __name__ == "__main__":
    asyncio.run(main())
