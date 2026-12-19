# Python examples

Run these commands from `roomkit-examples/python/` with Python 3.12+ and
[uv](https://docs.astral.sh/uv/). The lockfile installs RoomKit 0.125.0.
All four examples run without credentials or device access.

| Topic | Source | Command |
| --- | --- | --- |
| Rooms | [Room timers](rooms/room_lifecycle.py) | `uv run --locked python -m rooms.room_lifecycle` |
| Rooms | [Message moderation](rooms/hook_moderation.py) | `uv run --locked python -m rooms.hook_moderation` |
| Agents | [Correct a running turn](agents/agent_steered_turn.py) | `uv run --locked python -m agents.agent_steered_turn` |
| Desktop | [Check a simulated click](desktop/desktop_observations.py) | `uv run --locked python -m desktop.desktop_observations` |

The desktop example compares four ways to schedule reads and handle stale
results. Look for the audit event, the model's view and the final heading.

Running a module with `-m` makes [shared](shared/) importable from every
category. The room, channels, hooks and tools stay visible in the example.

[Compare the results with Rust](../README.md)
