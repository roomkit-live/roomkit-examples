.PHONY: check check-python check-rust test-python
check: check-python check-rust

check-python: test-python
	cd python && uv run --locked python ../scripts/check.py

test-python:
	cd python && uv run --locked --group test python -m pytest -q

check-rust:
	uv run --no-project --python '>=3.12' python scripts/check_rust.py
