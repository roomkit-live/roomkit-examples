.PHONY: check
check:
	cd python && uv run --locked python ../scripts/check.py
