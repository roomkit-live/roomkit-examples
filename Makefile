.PHONY: check check-python check-rust test-python
check: check-python check-rust

check-python: test-python
	cd python && uv run --locked python ../scripts/check.py

test-python:
	cd python && uv run --locked --group test python -m pytest -q

check-rust:
	uv run --no-project --python '>=3.12' python scripts/check_rust.py

.PHONY: check-tools check-providers
check-tools:
	uv run --no-project --python '>=3.12' python scripts/check_integrations.py tools

check-providers:
	uv run --no-project --python '>=3.12' python scripts/check_integrations.py providers
