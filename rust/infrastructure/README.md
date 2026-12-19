# Infrastructure

Run from `roomkit-examples/rust/`. [All Rust examples](../README.md)

| Source | Scenario | Command |
| --- | --- | --- |
| [close_with_work_in_flight](close_with_work_in_flight.rs) | Close RoomKit while deliveries are still running | `cargo run --locked --example close_with_work_in_flight` |
| [file_event_source](file_event_source.rs) | Report a file change to one agent | `cargo run --locked --example file_event_source` |
| [telemetry](telemetry.rs) | Trace the processing of a message | `cargo run --locked --example telemetry` |
| [turns_executor_organizations](turns_executor_organizations.rs) | Assign workers by organization | `cargo run --locked --example turns_executor_organizations` |
| [turns_submit_to_executor](turns_submit_to_executor.rs) | Submit a turn to a reserved worker | `cargo run --locked --example turns_submit_to_executor` |
