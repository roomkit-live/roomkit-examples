# Rust examples

Run these commands from `roomkit-examples/rust/` with Rust 1.92+ and Cargo.
[Cargo.toml](Cargo.toml) pins both SDK crates to the same Git revision.
All four examples run without credentials or device access.

| Topic | Source | Command |
| --- | --- | --- |
| Rooms | [Room timers](rooms/room_lifecycle.rs) | `cargo run --locked --example room_lifecycle` |
| Rooms | [Message moderation](rooms/hook_moderation.rs) | `cargo run --locked --example hook_moderation` |
| Agents | [Correct a running turn](agents/agent_steered_turn.rs) | `cargo run --locked --example agent_steered_turn` |
| Desktop | [Check a simulated click](desktop/desktop_observations.rs) | `cargo run --locked --example desktop_observations` |

The desktop example follows one simulated click from the tool event to the
model's fresh read. The lifecycle example also covers reopening and archiving.

The [shared library](shared/lib.rs) supplies deterministic clocks, recording
transports and checks. A failed check returns a nonzero exit code.

[Compare the results with Python](../README.md)
