# Infrastructure

Configure storage, telemetry and turn execution. [All Python examples](../README.md)

Run from `roomkit-examples/python/`. Check the source for credentials, devices,
extra software and arguments before running an example.

SQLite now requires RoomKit Providers 0.7.0 or later. If you ran these
examples with 0.6.0, refresh the environment with
`uv sync --locked --group test --extra providers`. Before pointing
`ROOMKIT_DB` at an existing database, [check the schema and upgrade a copy
if needed](https://github.com/roomkit-live/roomkit-docs/blob/main/docs/guides/migrating-providers.md#upgrade-an-existing-sqlite-database).

| Source | Scenario | Launch command |
| --- | --- | --- |
| [circuit_breaker_retry](circuit_breaker_retry.py) | Retry and the circuit breaker on a channel's deliveries | `uv run --locked python -m infrastructure.circuit_breaker_retry` |
| [close_with_work_in_flight](close_with_work_in_flight.py) | Close a kit while work is in flight, and read what each call got back | `uv run --locked python -m infrastructure.close_with_work_in_flight` |
| [delivery_backend](delivery_backend.py) | Persistent delivery with InMemoryDeliveryBackend | `uv run --locked python -m infrastructure.delivery_backend` |
| [delivery_redis](delivery_redis.py) | Redis-backed persistent delivery | `uv run --locked --extra providers python -m infrastructure.delivery_redis` |
| [external_event_delivery](external_event_delivery.py) | Target an agent with an external event, then safely replay its publication | `uv run --locked python -m infrastructure.external_event_delivery` |
| [postgres_store](postgres_store.py) | PostgreSQL storage backend | `uv run --locked --extra postgres python -m infrastructure.postgres_store` |
| [rate_limiting](rate_limiting.py) | Rate limiting on channel bindings and on inbound messages | `uv run --locked python -m infrastructure.rate_limiting` |
| [sqlite_store](sqlite_store.py) | Embedded SQLite storage backend | `uv run --locked --extra providers python -m infrastructure.sqlite_store` |
| [store_filtered_count](store_filtered_count.py) | Count a room's events exactly, with the filter a page would use | `uv run --locked python -m infrastructure.store_filtered_count` |
| [store_snapshots](store_snapshots.py) | Change a stored room the way every store keeps: a copy, then a write | `uv run --locked --extra providers python -m infrastructure.store_snapshots` |
| [telemetry_console](telemetry_console.py) | Telemetry with ConsoleTelemetryProvider — logs span summaries to terminal | `uv run --locked python -m infrastructure.telemetry_console` |
| [telemetry_otel](telemetry_otel.py) | Telemetry with OpenTelemetryProvider — bridges to the OTel SDK | `uv run --locked --extra opentelemetry python -m infrastructure.telemetry_otel` |
| [telemetry_otel_turns](telemetry_otel_turns.py) | One trace across processes: an agent's turn runs elsewhere (RFC §10.6.9) | `uv run --locked --extra redis --extra opentelemetry python -m infrastructure.telemetry_otel_turns` |
| [telemetry_pyroscope](telemetry_pyroscope.py) | Continuous CPU profiling with Pyroscope | `uv run --locked --extra pyroscope python -m infrastructure.telemetry_pyroscope` |
| [testing_channels](testing_channels.py) | A room tested without a provider: a transport that records what it is handed, and an agent that answers with a fixed reply | `uv run --locked python -m infrastructure.testing_channels` |
| [turn_error_classes](turn_error_classes.py) | An application's error crosses the turn backend as its own class | `uv run --locked python -m infrastructure.turn_error_classes` |
| [turns_distributed_in_memory](turns_distributed_in_memory.py) | A room's turn runs on an executor of another node (RFC §10.6.7, §10.6.8) | `uv run --locked python -m infrastructure.turns_distributed_in_memory` |
| [turns_executor_organizations](turns_executor_organizations.py) | Executors that serve the organizations they declare (RFC §10.6.7, §17.2) | `uv run --locked python -m infrastructure.turns_executor_organizations` |
| [turns_executor_pool](turns_executor_pool.py) | An organization's agents on a pool of generic executors, carried by Redis (RFC §10.6.7) | `uv run --locked --extra redis python -m infrastructure.turns_executor_pool` |
| [turns_redis](turns_redis.py) | An agent's turns run in another process, carried by Redis (RFC §10.6) | `uv run --locked --extra redis python -m infrastructure.turns_redis` |
| [turns_submit_to_executor](turns_submit_to_executor.py) | A turn submitted to the worker a host reserved (RFC §10.6.7) | `uv run --locked python -m infrastructure.turns_submit_to_executor` |
| [usage_each_generation](usage_each_generation.py) | What a long turn uses, step by step, and after it is cut | `uv run --locked python -m infrastructure.usage_each_generation` |
