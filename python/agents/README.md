# Agents

Build agents, steer turns and manage memory. [All Python examples](../README.md)

Run from `roomkit-examples/python/`. Check the source for credentials, devices,
extra software and arguments before running an example.

| Source | Scenario | Launch command |
| --- | --- | --- |
| [agent_steered_turn](agent_steered_turn.py) | Write to an agent while it works: its running turn reads the message | `uv run --locked python -m agents.agent_steered_turn` |
| [agent_turns_in_order](agent_turns_in_order.py) | Give one agent several tasks in a room: it does them one after the other | `uv run --locked python -m agents.agent_turns_in_order` |
| [ai_activity_persistence](ai_activity_persistence.py) | Activity persistence — interleaved tool call events in the store | `uv run --locked python -m agents.ai_activity_persistence` |
| [ai_attached_media](ai_attached_media.py) | Files an application keeps beside a message's words, seen by the model | `uv run --locked python -m agents.ai_attached_media` |
| [ai_continuation_policy](ai_continuation_policy.py) | Go on when a model announces an action and stops: an AI channel's continuation policy | `uv run --locked python -m agents.ai_continuation_policy` |
| [ai_eviction](ai_eviction.py) | AI Eviction — automatic pagination of large tool results | `uv run --locked --extra anthropic python -m agents.ai_eviction` |
| [ai_finish_reason](ai_finish_reason.py) | A custom AI provider ends each generation in the contract's one vocabulary | `uv run --locked python -m agents.ai_finish_reason` |
| [ai_image_reference](ai_image_reference.py) | An image by reference: the application keeps its media, the model still sees it | `uv run --locked python -m agents.ai_image_reference` |
| [ai_knowledge_scoring](ai_knowledge_scoring.py) | Knowledge retrieval and response scoring example | `uv run --locked python -m agents.ai_knowledge_scoring` |
| [ai_memory](ai_memory.py) | AI Memory — SummarizingMemory for long conversations | `uv run --locked --extra anthropic python -m agents.ai_memory` |
| [ai_multi_speaker](ai_multi_speaker.py) | Speaker attribution in multi-speaker rooms | `uv run --locked python -m agents.ai_multi_speaker` |
| [ai_planning](ai_planning.py) | AI Planning — structured task tracking with plan_tasks tool | `uv run --locked --extra anthropic python -m agents.ai_planning` |
| [ai_response_schema](ai_response_schema.py) | Response schema — an AI provider answers in a JSON shape you declare | `uv run --locked python -m agents.ai_response_schema` |
| [ai_shared_agent_rooms](ai_shared_agent_rooms.py) | One agent shared by two rooms: what its turns read, and a Stop scoped to one room | `uv run --locked python -m agents.ai_shared_agent_rooms` |
| [ai_thinking](ai_thinking.py) | AI thinking / reasoning with per-room thinking budget | `uv run --locked python -m agents.ai_thinking` |
| [ai_turn_budget](ai_turn_budget.py) | AI Turn Budget — cap what one agent turn may spend | `uv run --locked --extra anthropic python -m agents.ai_turn_budget` |
| [ai_turn_config](ai_turn_config.py) | Per-turn AI configuration with config_provider | `uv run --locked python -m agents.ai_turn_config` |
| [answering_some_people](answering_some_people.py) | An agent that listens to everyone in the room but answers only some people | `uv run --locked python -m agents.answering_some_people` |
| [classifier_judgments](classifier_judgments.py) | Narrow judgments composed in code: a classifier decides whether Nova speaks | `uv run --locked --extra typesafe python -m agents.classifier_judgments` |
| [declared_agent](declared_agent.py) | The room's owner holds an agent by its declaration alone (RFC §10.6.2) | `uv run --locked python -m agents.declared_agent` |
| [memory_provider](memory_provider.py) | Memory provider example — custom AI context construction | `uv run --locked python -m agents.memory_provider` |
| [regenerate_answer](regenerate_answer.py) | Regenerate the agent's last answer | `uv run --locked python -m agents.regenerate_answer` |
| [response_tracking](response_tracking.py) | Response tracking — every answer names the request it answers (RFC §8.5) | `uv run --locked python -m agents.response_tracking` |
| [thought_after_turn](thought_after_turn.py) | A thought that lands after its turn ended still reaches the room | `uv run --locked python -m agents.thought_after_turn` |

## RoomKit Providers

| Source | Scenario | Command |
| --- | --- | --- |
| [`anthropic_agent`](providers/anthropic_agent.py) | Connect an agent to an Anthropic-compatible test service | `uv run --locked --extra providers python -m agents.providers.anthropic_agent` |
| [`roomkit_agent`](providers/roomkit_agent.py) | Run a RoomKit agent against a local model fixture | `uv run --locked --extra providers python -m agents.providers.roomkit_agent` |
