# Telephony

Handle SIP calls and RTP media. [All Python examples](../README.md)

Run from `roomkit-examples/python/`. Check the source for credentials, devices,
extra software and arguments before running an example.

| Source | Scenario | Launch command |
| --- | --- | --- |
| [realtime_voice_sip_elevenlabs](realtime_voice_sip_elevenlabs.py) | SIP calls routed to ElevenLabs Conversational AI | `uv run --locked --extra sip --extra realtime-elevenlabs python -m telephony.realtime_voice_sip_elevenlabs` |
| [realtime_voice_sip_gemini](realtime_voice_sip_gemini.py) | SIP calls routed to Gemini Live for speech-to-speech AI | `uv run --locked --extra sip --extra realtime-gemini python -m telephony.realtime_voice_sip_gemini` |
| [rtp_gradium_stt](rtp_gradium_stt.py) | RTP receiver with Gradium STT transcription | `uv run --locked --extra rtp --extra providers python -m telephony.rtp_gradium_stt` |
| [rtp_video_call](rtp_video_call.py) | RTP audio+video direct transport | `uv run --locked --extra rtp --extra video python -m telephony.rtp_video_call` |
| [sip_anam_avatar](sip_anam_avatar.py) | SIP-to-Anam AI Avatar bridge | `uv run --locked --extra anam --extra sip --extra video --extra local-video python -m telephony.sip_anam_avatar` |
| [sip_openai_anam_avatar](sip_openai_anam_avatar.py) | SIP + OpenAI Realtime + Anam Avatar | `uv run --locked --extra anam --extra sip --extra video --extra local-video --extra realtime-openai python -m telephony.sip_openai_anam_avatar` |
| [sip_send_video](sip_send_video.py) | SIP send video: answer a SIP call and stream a test pattern to the caller | `uv run --locked --extra sip --extra video python -m telephony.sip_send_video` |
| [sip_video_bridge](sip_video_bridge.py) | Bridge two SIP audio+video calls | `uv run --locked --extra sip --extra video python -m telephony.sip_video_bridge` |
| [sip_video_call](sip_video_call.py) | SIP audio+video call handler | `uv run --locked --extra sip --extra video python -m telephony.sip_video_call` |
| [voice_bridge_with_ai](voice_bridge_with_ai.py) | Bridge a multi-party call with an AI moderator that can speak | `uv run --locked python -m telephony.voice_bridge_with_ai` |
| [voice_multibackend_bridge](voice_multibackend_bridge.py) | Multi-transport audio bridge: SIP phones and browsers in one room, with a live analyst | `uv run --locked --extra sip --extra fastrtc --extra deepgram --extra providers python -m telephony.voice_multibackend_bridge` |
| [voice_rtp](voice_rtp.py) | RTP voice backend demo | `uv run --locked --extra rtp python -m telephony.voice_rtp` |
| [voice_sip](voice_sip.py) | SIP voice backend example | `uv run --locked --extra sip python -m telephony.voice_sip` |
| [voice_sip_auth](voice_sip_auth.py) | SIP voice backend with authentication and registrar support | `uv run --locked --extra sip python -m telephony.voice_sip_auth` |
| [voice_sip_bridge](voice_sip_bridge.py) | Bridge two SIP calls with live transcription | `uv run --locked --extra sip --extra deepgram python -m telephony.voice_sip_bridge` |
| [voice_sip_bridge_summary](voice_sip_bridge_summary.py) | Bridge SIP calls with live transcription and AI meeting summary | `uv run --locked --extra sip --extra deepgram --extra providers python -m telephony.voice_sip_bridge_summary` |
| [voice_sip_comfort_noise](voice_sip_comfort_noise.py) | SIP voice backend with RFC 3389 comfort noise on outbound silence | `uv run --locked --extra sip python -m telephony.voice_sip_comfort_noise` |
| [voice_sip_dial](voice_sip_dial.py) | Outbound SIP call with Gemini Live speech-to-speech AI | `uv run --locked --extra sip --extra realtime-gemini python -m telephony.voice_sip_dial` |
| [voice_sip_dtmf](voice_sip_dtmf.py) | Send DTMF tones during a SIP call via AI tool calling | `uv run --locked --extra sip python -m telephony.voice_sip_dtmf` |
| [voice_sip_local_agent](voice_sip_local_agent.py) | SIP calls routed to a fully local AI agent (no cloud APIs) | `uv run --locked --extra sip --extra openai --extra sherpa-onnx python -m telephony.voice_sip_local_agent` |
| [voice_sip_packet_loss](voice_sip_packet_loss.py) | SIP voice backend with packet loss concealment (PLC) | `uv run --locked --extra sip python -m telephony.voice_sip_packet_loss` |
| [voice_sip_play_prompt](voice_sip_play_prompt.py) | Play a pre-recorded WAV prompt to a caller while the AI stays silent | `uv run --locked --extra sip python -m telephony.voice_sip_play_prompt` |

## RoomKit Tools

| Source | Scenario | Command |
| --- | --- | --- |
| [`roomkit_sip_loopback`](tools/roomkit_sip_loopback.py) | Connect two local SIP endpoints with scripted speech | `uv run --locked --extra tools --extra sip python -m telephony.tools.roomkit_sip_loopback` |
| [`telephony_controls`](tools/telephony_controls.py) | Transfer a call between local endpoints | `uv run --locked --extra tools --extra sip python -m telephony.tools.telephony_controls` |
