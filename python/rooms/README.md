# Rooms and hooks

Create rooms, moderate messages and manage membership. [All Python examples](../README.md)

Run from `roomkit-examples/python/`. Check the source for credentials, devices,
extra software and arguments before running an example.

| Source | Scenario | Launch command |
| --- | --- | --- |
| [agent_presence](agent_presence.py) | Which executors serve a room's agents, and their presence as it changes (RFC §10.6.7) | `uv run --locked python -m rooms.agent_presence` |
| [channel_mute_unmute](channel_mute_unmute.py) | Channel muting and unmuting | `uv run --locked python -m rooms.channel_mute_unmute` |
| [conversation_order](conversation_order.py) | Read a conversation in the order it was written, live and from the store | `uv run --locked python -m rooms.conversation_order` |
| [custom_identity_resolver](custom_identity_resolver.py) | Custom identity resolver | `uv run --locked python -m rooms.custom_identity_resolver` |
| [deferred_inbound](deferred_inbound.py) | Deferred delivery — return the committed event, let the agent's turn follow | `uv run --locked python -m rooms.deferred_inbound` |
| [guardrails](guardrails.py) | Multi-layer guardrails: input filtering, PII redaction, output guards, and tool policies | `uv run --locked python -m rooms.guardrails` |
| [hook_after_tool_round](hook_after_tool_round.py) | Act between two rounds of a tool loop with AFTER_TOOL_ROUND | `uv run --locked python -m rooms.hook_after_tool_round` |
| [hook_inject_welcome](hook_inject_welcome.py) | Auto-inject welcome messages with hooks | `uv run --locked python -m rooms.hook_inject_welcome` |
| [hook_logging_analytics](hook_logging_analytics.py) | Async hooks for logging and analytics | `uv run --locked python -m rooms.hook_logging_analytics` |
| [hook_moderation](hook_moderation.py) | Content moderation with BEFORE_BROADCAST hooks | `uv run --locked python -m rooms.hook_moderation` |
| [hook_observer_depth](hook_observer_depth.py) | Hooks that ask an agent again after its answers: two end at the depth limit, the third goes on as long as it decides | `uv run --locked python -m rooms.hook_observer_depth` |
| [hook_off_lock_check](hook_off_lock_check.py) | A slow content check that runs off the room lock, and fails closed | `uv run --locked python -m rooms.hook_off_lock_check` |
| [host_post](host_post.py) | The host writes to a room's people in its own name: kit.post() | `uv run --locked python -m rooms.host_post` |
| [identity_verification](identity_verification.py) | Identity verification: the person writing has proven who they are (RFC §11.7) | `uv run --locked python -m rooms.identity_verification` |
| [instruction_event](instruction_event.py) | Directing an agent without putting words in anyone's mouth (RFC §10.1.1) | `uv run --locked python -m rooms.instruction_event` |
| [presence_tracking](presence_tracking.py) | Presence tracking — online/away/offline status | `uv run --locked python -m rooms.presence_tracking` |
| [quickstart](quickstart.py) | RoomKit quickstart — two WebSocket users chatting with an AI assistant | `uv run --locked python -m rooms.quickstart` |
| [response_visibility](response_visibility.py) | Response visibility — control where AI responses are delivered | `uv run --locked python -m rooms.response_visibility` |
| [room_lifecycle](room_lifecycle.py) | Room lifecycle — create, pause, close, timers | `uv run --locked python -m rooms.room_lifecycle` |
| [room_membership](room_membership.py) | Explicit room membership and "seen by" aggregation | `uv run --locked python -m rooms.room_membership` |
