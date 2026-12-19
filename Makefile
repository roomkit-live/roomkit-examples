.PHONY: check test-python
check: test-python
	cd python && uv run --locked python ../scripts/check.py

test-python:
	cd python && uv run --locked --group test python -m pytest -q
