# Conferencing

Manage meetings, participants and conference media. [All Python examples](../README.md)

Run from `roomkit-examples/python/`. Check the source for credentials, devices,
extra software and arguments before running an example.

| Source | Scenario | Launch command |
| --- | --- | --- |
| [ai_people_taking_part](ai_people_taking_part.py) | Who takes part: an agent that joins a meeting knows who is there | `uv run --locked python -m conferencing.ai_people_taking_part` |
| [conference_ai_meeting](conference_ai_meeting.py) | The AI answers the meeting — the real STT -> LLM -> TTS loop, end to end | `uv run --locked python -m conferencing.conference_ai_meeting` |
| [conference_fault_injection](conference_fault_injection.py) | Testing a conference against a backend that misbehaves | `uv run --locked python -m conferencing.conference_fault_injection` |
| [conference_identity_provenance](conference_identity_provenance.py) | Who a conference believes when it identifies a participant | `uv run --locked python -m conferencing.conference_identity_provenance` |
| [conference_livekit](conference_livekit.py) | A real conference: two humans, one bot, a LiveKit SFU | `uv run --locked --extra livekit python -m conferencing.conference_livekit` |
| [conference_notetaker_on_demand](conference_notetaker_on_demand.py) | A notetaker that enters when the host asks — and leaves when dismissed | `uv run --locked python -m conferencing.conference_notetaker_on_demand` |
| [conference_quickstart](conference_quickstart.py) | A conference end-to-end, with nothing real attached | `uv run --locked python -m conferencing.conference_quickstart` |
| [conference_realtime_ai](conference_realtime_ai.py) | Speech-to-speech in a conference — the realtime AI as a participant | `uv run --locked python -m conferencing.conference_realtime_ai` |
| [conference_recording_result](conference_recording_result.py) | Learning where a conference recording was written | `uv run --locked python -m conferencing.conference_recording_result` |
| [conference_vision](conference_vision.py) | Ask about a shared screen in a simulated meeting | `uv run --locked python -m conferencing.conference_vision` |
| [meeting_transcription](meeting_transcription.py) | Turn a meeting recording into minutes posted in a room | `uv run --locked --extra gemini python -m conferencing.meeting_transcription` |
| [raise_hand_on_offer](raise_hand_on_offer.py) | An agent that raises its hand instead of offering, in code | `uv run --locked python -m conferencing.raise_hand_on_offer` |
| [speaking_judgments](speaking_judgments.py) | A speak policy on judgments: whether Nova speaks, decided by a classifier | `uv run --locked --extra typesafe python -m conferencing.speaking_judgments` |
| [speaking_turns](speaking_turns.py) | An agent that does not answer every turn: a speak policy on its AI channel | `uv run --locked python -m conferencing.speaking_turns` |
| [thinking_while_listening](thinking_while_listening.py) | An agent that thinks while it listens, and raises its hand when it knows | `uv run --locked --extra typesafe python -m conferencing.thinking_while_listening` |
| [voice_bridge_summary](voice_bridge_summary.py) | Bridge a multi-party call and summarize the conversation with AI | `uv run --locked python -m conferencing.voice_bridge_summary` |
