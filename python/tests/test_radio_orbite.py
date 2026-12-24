"""The radio example saves the native dialogue events and a PCM mix."""

from __future__ import annotations

import argparse
import json
import wave
from collections.abc import AsyncIterator
from pathlib import Path

import pytest
from roomkit.voice import AudioChunk


async def test_radio_show_exports_audio_and_word_times(
    monkeypatch: pytest.MonkeyPatch, tmp_path: Path
) -> None:
    pytest.importorskip("roomkit_providers")
    from roomkit_providers.tts.gradium import GradiumDialogueEvent, GradiumTTSProvider

    from voice.assistants import radio_orbite

    async def events(self, turns, voices, *, separate_output_streams):
        assert voices == radio_orbite.VOICES
        assert not separate_output_streams
        assert [turn.speaker async for turn in turns] == [
            name for name, _, _ in radio_orbite.SCRIPT
        ]
        yield GradiumDialogueEvent("Chloé", 0.1, 0.4, text="Bonsoir")
        yield GradiumDialogueEvent(None, None, None, audio=AudioChunk(bytes(2), sample_rate=48000))

    monkeypatch.setattr(GradiumTTSProvider, "dialogue_events", events)
    monkeypatch.setenv("GRADIUM_API_KEY", "fixture")
    monkeypatch.setenv("GRADIUM_REGION", "us")
    output = tmp_path / "radio"
    await radio_orbite.main(argparse.Namespace(topic=None, model="", output=output, tracks=False))
    assert json.loads((output / "words.json").read_text())[0]["speaker"] == "Chloé"
    with wave.open(str(output / "mix.wav")) as wav:
        assert wav.getframerate() == 48000 and wav.getnframes() == 1


async def test_radio_writer_preserves_partial_names_and_last_word() -> None:
    from voice.assistants.radio_orbite import parse_lines

    async def tokens() -> AsyncIterator[str]:
        for token in ("Chlo", "é|Bon", "soir.\nM", "ax|Salut."):
            yield token

    assert [(t.speaker, t.text) async for t in parse_lines(tokens())] == [
        ("Chloé", "Bonsoir."),
        ("Max", "Salut."),
    ]
