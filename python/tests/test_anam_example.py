"""Verify the persona sent to Anam without opening a camera or a cloud session."""

from __future__ import annotations

from contextlib import asynccontextmanager
from typing import Any

import pytest
from roomkit.voice import VoiceSession

pytest.importorskip("roomkit_providers")
anam = pytest.importorskip("anam")


@pytest.mark.parametrize("saved", [False, True])
async def test_avatar_model_only_applies_to_inline_personas(
    monkeypatch: pytest.MonkeyPatch, saved: bool
) -> None:
    from realtime.realtime_av_anam import build_provider

    configs = []

    @asynccontextmanager
    async def connect(client: Any):
        configs.append(client.get_persona_config().to_dict())
        yield anam.Session(client)

    monkeypatch.setattr(anam.AnamClient, "connect", connect)
    monkeypatch.setenv("ANAM_AVATAR_MODEL", "cara-4.1-express")
    monkeypatch.setenv("ANAM_AVATAR_ID", "avatar")
    monkeypatch.setenv("ANAM_VOICE_ID", "voice")
    monkeypatch.setenv("ANAM_LLM_ID", "model")
    if saved:
        monkeypatch.setenv("ANAM_PERSONA_ID", "guide")
    else:
        monkeypatch.delenv("ANAM_PERSONA_ID", raising=False)
    provider = build_provider("local-placeholder")
    try:
        await provider.connect(VoiceSession("s", "room", "caller", "voice"))
    finally:
        await provider.close()
    assert len(configs) == 1
    if saved:
        assert configs[0]["personaId"] == "guide"
        assert "avatarModel" not in configs[0]
    else:
        assert configs[0]["avatarId"] == "avatar"
        assert configs[0]["avatarModel"] == "cara-4.1-express"
