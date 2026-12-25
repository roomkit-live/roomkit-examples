# Rust examples

Run from `roomkit-examples/rust/` with Rust 1.92+ and Cargo.
[Cargo.toml](Cargo.toml) uses one SDK revision for all RoomKit crates.
The first run downloads dependencies. Each SDK example runs locally with
simulated services and checks its result before exiting.

```sh
cargo run --locked --example echo_room
```

The [shared library](shared/lib.rs) supplies clocks, recording transports
and checks. The [Python catalogue](../python/README.md) uses the same topic names.

| Topic | Programs |
| --- | ---: |
| [Rooms and hooks](rooms/README.md) | 16 |
| [Messaging](messaging/README.md) | 3 |
| [Agents](agents/README.md) | 2 |
| [Orchestration](orchestration/README.md) | 4 |
| [Models](models/README.md) | 1 |
| [Tools and skills](tools/README.md) | 23 |
| [Voice](voice/README.md) | 1 |
| [Realtime voice](realtime/README.md) | 2 |
| [Conferencing](conferencing/README.md) | 2 |
| [Media](media/README.md) | 3 |
| [Desktop](desktop/README.md) | 1 |
| [Infrastructure](infrastructure/README.md) | 5 |
| [Provider integrations](providers/README.md) | 38 |

The 20 [Tools integrations](tools/README.md#roomkit-tools) and 38
[Providers integrations](providers/README.md) use separate Cargo packages.
Run their commands from `rust/tools/` or `rust/providers/` with Rust 1.94.1+.
The other 43 examples use the SDK package at `rust/`.

To run every Rust SDK example, use `make check-rust` at the repository root
with uv installed. The check runner uses Python to read the Cargo manifest.
Running an individual Rust example only requires Cargo and Rust.

[Find an old path](../MIGRATION.md)
