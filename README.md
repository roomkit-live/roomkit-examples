# RoomKit examples

Learn RoomKit by running the same task in Python or Rust. Start with a room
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

See the [Python commands](python/README.md) or [Rust commands](rust/README.md).
The languages share scenario names. Each uses its own SDK and helpers.

## Working on the examples

Run `make check` from the root with both toolchains installed. It checks
catalogue links, public Python imports and Cargo targets, then runs the eight
programs. See [contributing](CONTRIBUTING.md) and the [old paths](MIGRATION.md).

Other examples still live in the [Python SDK](https://github.com/roomkit-live/roomkit/tree/main/examples)
and [Rust SDK](https://github.com/roomkit-live/roomkit-rs/tree/main/examples).
