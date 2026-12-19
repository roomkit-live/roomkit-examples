# Contributing examples

1. Pick the task the reader wants to accomplish. Put the file in one topic
   under `python/` or `rust/`. Reuse the name across languages when both
   examples demonstrate the same outcome.
2. Keep the RoomKit calls and the decisions the example teaches in the file.
   Share repeated setup such as logging, clocks and test transports through
   [Python shared](python/shared/) or [Rust shared](rust/shared/).
3. State the run command, permissions and expected result. Identify simulated
   providers. Keep resources specific to an application beside it.
4. Use public SDK imports. Run Python modules from `python/` with `python -m`.
   Register Rust targets in [Cargo.toml](rust/Cargo.toml). Commit the lockfiles.
5. Check the outcome with Python assertions or Rust `shared::Checks`. Link
   the program from the [catalogue](README.md) and its language index.
6. Add a Python example to `OFFLINE` in [the check script](scripts/check.py)
   only when it runs without devices, user input or services. All Rust targets
   currently run unattended. Keep live actions and paid calls out of these checks.

Use `make check-python` for Python tests and catalogue checks, `make check-rust`
for Rust executions, and `make check` for both. To try a candidate Rust SDK
without editing either lockfile, use
`python3 scripts/check_rust.py --sdk ../roomkit-rs` with Python 3.11+.
