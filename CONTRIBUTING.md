# Contributing examples

1. Pick the task the reader wants to accomplish. Put the file in one topic
   under `python/` or `rust/`. Reuse the name across languages when both
   examples demonstrate the same outcome.
2. Keep the RoomKit calls and the decisions the example teaches in the file.
   Share repeated setup such as logging, clocks and test transports through
   [Python shared](python/shared/) or [Rust shared](rust/shared/).
3. State the run command, permissions and expected result. Identify simulated
   providers. Keep resources specific to an application beside it.
4. Use public SDK imports for contracts and mocks. Import migrated providers
   and tools directly from `roomkit_providers` and `roomkit_tools`. The offline
   check rejects deprecated SDK aliases. Run Python modules from `python/` with `python -m`.
   Register Rust targets in the matching manifest for the [SDK](rust/Cargo.toml),
   [Tools](rust/tools/Cargo.toml) or [Providers](rust/providers/Cargo.toml).
   Commit the lockfiles.
5. Check the outcome with Python assertions or Rust `shared::Checks`. Link
   the program from the [catalogue](README.md) and its language index.
6. Add a Python example to `OFFLINE` in [the check script](scripts/check.py)
   only when it runs without devices, user input or services. The Rust SDK targets
   run unattended. For Tools and Providers add only scripted scenarios to
   [the integration checks](scripts/check_integrations.py). Keep live actions,
   credentials, hardware and paid calls out of these checks.

Use `make check-python` for Python tests and catalogue checks, `make check-rust`
for Rust executions, and `make check` for both. To try a candidate Rust SDK
without editing either lockfile, use
`python3 scripts/check_rust.py --sdk ../roomkit-rs` with Python 3.11+.

For the Rust integrations use Rust 1.94.1+ and `make check-tools check-providers`.
Node.js runs the web chat check. Use `make examples` in a sibling Tools or
Providers checkout to exercise its current code. That target builds a temporary
copy of the package against local crates. The temporary Providers manifest
uses the checkout's RoomKit revision so that the examples and providers share
the same Rust types. Cargo starts from the local
workspace's lockfile and resolves any extra dependencies in the temporary
copy. Both repositories keep their original lockfiles.
Providers also checks its media examples there. See each repository's
contributing guide for platform dependencies and network isolation.
