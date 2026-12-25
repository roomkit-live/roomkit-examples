# RoomKit examples

Explore 380 Python programs and 101 Rust examples by topic. The four
examples below show the same tasks in both languages. Start with a room
that pauses after inactivity and closes when its timer expires.

**Python** · Python 3.12+ and [uv](https://docs.astral.sh/uv/)

```sh
cd python
uv run --locked python -m rooms.room_lifecycle
```

**Rust** · [Rust 1.92+ and Cargo](https://rustup.rs/)

```sh
cd rust
cargo run --locked --example room_lifecycle
```

Run either block from the repository root. The first run downloads dependencies.
All four scenarios then run locally without accounts, API keys, microphones
or screen access. Each program checks its own result.

## Choose a task

| Task | Python | Rust | Expected result |
| --- | --- | --- | --- |
| Manage a room | [room_lifecycle](python/rooms/room_lifecycle.py) | [room_lifecycle](rust/rooms/room_lifecycle.rs) | Timers pause and close a room. Both hooks fire. |
| Moderate messages before delivery | [hook_moderation](python/rooms/hook_moderation.py) | [hook_moderation](rust/rooms/hook_moderation.rs) | One message is blocked and the agent receives a redacted phone number. |
| Correct a request while a tool runs | [agent_steered_turn](python/agents/agent_steered_turn.py) | [agent_steered_turn](rust/agents/agent_steered_turn.rs) | The agent replies once with `a.py, main.py`. |
| Verify a click on a simulated desktop | [desktop_observations](python/desktop/desktop_observations.py) | [desktop_observations](rust/desktop/desktop_observations.rs) | A fresh read confirms Alice. The audit log retains the original heading. |

[Monitor both sides of a call](python/realtime/README.md#monitor-both-sides-of-a-call)
from the terminal with the [audio telemetry example](python/realtime/providers/audio_telemetry.py).
Start with two simulated tracks or talk to Gemini Live.

## Browse by topic

Check the source of each live example for required keys, services, hardware
and permissions. Some programs can make calls or control the desktop.

| Topic | Python | Rust |
| --- | ---: | ---: |
| Rooms and hooks | [20](python/rooms/README.md) | [16](rust/rooms/README.md) |
| Messaging | [35](python/messaging/README.md) | [3](rust/messaging/README.md) |
| Agents | [26](python/agents/README.md) | [2](rust/agents/README.md) |
| Orchestration | [38](python/orchestration/README.md) | [4](rust/orchestration/README.md) |
| Models | [28](python/models/README.md) | [1](rust/models/README.md) |
| Tools and skills | [45](python/tools/README.md) | [23](rust/tools/README.md) |
| Voice | [65](python/voice/README.md) | [1](rust/voice/README.md) |
| Realtime voice | [36](python/realtime/README.md) | [2](rust/realtime/README.md) |
| Telephony | [24](python/telephony/README.md) | — |
| Conferencing | [16](python/conferencing/README.md) | [2](rust/conferencing/README.md) |
| Media | [14](python/media/README.md) | [3](rust/media/README.md) |
| Desktop | [11](python/desktop/README.md) | [1](rust/desktop/README.md) |
| Infrastructure | [22](python/infrastructure/README.md) | [5](rust/infrastructure/README.md) |
| Provider integrations | See the Python topics above | [38](rust/providers/README.md) |

## Try Tools and Providers

[Tools](rust/tools/README.md#roomkit-tools) and [Providers](rust/providers/README.md)
have separate Rust packages with their own lockfiles and Rust 1.94.1 minimum.
Python examples use optional dependencies in the existing topic directories.
For Amazon Bedrock, [stream a reply with Ergo](python/models/README.md#amazon-ergo)
or [talk to Nova Sonic](python/realtime/README.md#amazon-nova-sonic).
To try a local voice, [choose a ZONOS3 speaker](python/voice/README.md#zonos3-mini).

| Try it | Python from `python/` | Rust from the indicated folder |
| --- | --- | --- |
| Read a file | `uv run --locked --extra tools python -m tools.files.roomkit_read` | From `rust/tools/` run `cargo run --locked --example read_file` |
| Chat with a local fixture | `uv run --locked --extra providers python -m agents.providers.roomkit_agent` | From `rust/providers/` run `cargo run --locked --example openai_agent` |

[Python setup](python/README.md) · [Rust setup](rust/README.md) · [Previous filenames](MIGRATION.md)

## Working on the examples

Run `make check` from the root with uv and Rust installed. It validates
catalogue links, Python syntax and public SDK imports, runs the Python tests
and the four introductory Python scenarios, and builds and runs the 43 Rust SDK
examples. Run `make check-tools` and `make check-providers` separately for the
scripted Rust integrations. Providers also needs Node.js for the web chat test.
See [contributing](CONTRIBUTING.md).
