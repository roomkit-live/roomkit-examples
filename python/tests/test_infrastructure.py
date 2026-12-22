"""Run the SQL examples without a database service or an audio device."""

from __future__ import annotations

from pathlib import Path

import pytest

pytest.importorskip("roomkit_providers")


async def test_sqlite_restart_and_search(tmp_path: Path, capsys: pytest.CaptureFixture[str]) -> None:
    from infrastructure import sqlite_store

    database = str(tmp_path / "restart.db")
    await sqlite_store.first_run(database)
    capsys.readouterr()
    await sqlite_store.after_restart(database)
    output = capsys.readouterr().out
    assert "Recovered timeline (5 messages)" in output
    search = output.split("search_events('duplicate charge')", 1)[1].split("--- search_events", 1)[0]
    assert "duplicate charge" in search.lower()


async def test_snapshot_updates_match_memory() -> None:
    from infrastructure import store_snapshots

    await store_snapshots.main()


async def test_voice_delivery_replay_after_restart(tmp_path: Path) -> None:
    from voice.assistants import voice_delivery_idempotency

    await voice_delivery_idempotency.demo(tmp_path / "delivery.db")
