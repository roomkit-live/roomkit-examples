# Realtime voice

Connect a live speech model to a voice channel. [All Python examples](../README.md)

Run from `roomkit-examples/python/`. Check the source for credentials, devices,
extra software and arguments before running an example.

| Source | Scenario | Launch command |
| --- | --- | --- |
| [openai_live_webrtc](openai_live_webrtc.py) | Start a direct GPT-Live call with optional camera sharing | `uv run --locked --extra realtime-openai --extra web python -m realtime.openai_live_webrtc` |
| [realtime_av_anam](realtime_av_anam.py) | Talk to an Anam AI avatar with your local mic and speakers | `uv run --locked --extra anam --extra local-audio --extra webrtc-aec python -m realtime.realtime_av_anam` |
| [realtime_av_bridge_detections](realtime_av_bridge_detections.py) | What a RealtimeAVBridge's video filters detect, handed to the application | `uv run --locked python -m realtime.realtime_av_bridge_detections` |
| [realtime_background_tools](realtime_background_tools.py) | Watch Gemini 3.8 Live Extended Thinking keep talking while a tool runs | `uv run --locked --extra realtime-gemini python -m realtime.realtime_background_tools` |
| [realtime_background_tools_mic](realtime_background_tools_mic.py) | RoomKit - hear a voice agent keep talking while a tool runs | `uv run --locked --extra realtime-gemini --extra local-audio python -m realtime.realtime_background_tools_mic` |
| [realtime_deepgram_tools](realtime_deepgram_tools.py) | Deepgram Voice Agent with tool calling | `uv run --locked --extra realtime-deepgram --extra local-audio --extra webrtc-aec python -m realtime.realtime_deepgram_tools` |
| [realtime_deferred_connection](realtime_deferred_connection.py) | Prepare a realtime provider while waiting for a client connection | `uv run --locked python -m realtime.realtime_deferred_connection` |
| [realtime_elevenlabs_tools](realtime_elevenlabs_tools.py) | ElevenLabs Conversational AI with client-side tool calling | `uv run --locked --extra realtime-elevenlabs --extra local-audio python -m realtime.realtime_elevenlabs_tools` |
| [realtime_human_input](realtime_human_input.py) | Ask a person from a speech-to-speech session with human_input_handler= | `uv run --locked python -m realtime.realtime_human_input` |
| [realtime_qwen_live_probe](realtime_qwen_live_probe.py) | Exercise a real Qwen Audio Live session through a RoomKit voice channel | `uv run --locked --extra websocket python -m realtime.realtime_qwen_live_probe frontend` |
| [realtime_redis](realtime_redis.py) | Distributed ephemeral events and status bus over Redis | `uv run --locked --extra redis python -m realtime.realtime_redis` |
| [realtime_skills](realtime_skills.py) | Load a canonical skill on demand over one bounded Gemini Live connection | `uv run --locked --extra realtime-gemini python -m realtime.realtime_skills` |
| [realtime_tool_call_cancelled](realtime_tool_call_cancelled.py) | A tool call the model abandons: the handler stops, the audit sees it | `uv run --locked python -m realtime.realtime_tool_call_cancelled` |
| [realtime_tool_gate](realtime_tool_gate.py) | One pre-execution gate for every realtime tool call | `uv run --locked python -m realtime.realtime_tool_gate` |
| [realtime_tool_images](realtime_tool_images.py) | A realtime model reads the screenshot a tool returns | `uv run --locked python -m realtime.realtime_tool_images` |
| [realtime_tool_observer_depth](realtime_tool_observer_depth.py) | Limit the number of times a hook asks a speech model to respond | `uv run --locked python -m realtime.realtime_tool_observer_depth` |
| [realtime_tool_policy](realtime_tool_policy.py) | A tool policy on a realtime voice agent, per participant role | `uv run --locked python -m realtime.realtime_tool_policy` |
| [realtime_tool_search](realtime_tool_search.py) | Exercise fixed-declaration Tool Search with Gemini Live and fictional data | `uv run --locked --extra realtime-gemini python -m realtime.realtime_tool_search` |
| [realtime_usage_accounting](realtime_usage_accounting.py) | Billing a realtime call: what the provider reports, and where to read it | `uv run --locked python -m realtime.realtime_usage_accounting` |
| [realtime_voice_fastrtc](realtime_voice_fastrtc.py) | Realtime voice with FastRTC (WebRTC) transport | `uv run --locked --extra realtime-gemini --extra fastrtc uvicorn realtime.realtime_voice_fastrtc:app` |
| [realtime_voice_gemini](realtime_voice_gemini.py) | Realtime voice with Gemini Live over a plain WebSocket | `uv run --locked --extra realtime-gemini --extra websocket python -m realtime.realtime_voice_gemini` |
| [realtime_voice_local_deepgram](realtime_voice_local_deepgram.py) | Speech-to-speech with Deepgram Voice Agent using local mic/speakers | `uv run --locked --extra realtime-deepgram --extra local-audio --extra webrtc-aec python -m realtime.realtime_voice_local_deepgram` |
| [realtime_voice_local_elevenlabs](realtime_voice_local_elevenlabs.py) | Speech-to-speech with ElevenLabs Conversational AI using local mic/speakers | `uv run --locked --extra realtime-elevenlabs --extra local-audio python -m realtime.realtime_voice_local_elevenlabs` |
| [realtime_voice_local_gemini](realtime_voice_local_gemini.py) | Speech-to-speech with Gemini Live using local mic/speakers | `uv run --locked --extra realtime-gemini --extra local-audio python -m realtime.realtime_voice_local_gemini` |
| [realtime_voice_local_openai](realtime_voice_local_openai.py) | Speech-to-speech with OpenAI Realtime using local mic/speakers | `uv run --locked --extra realtime-openai --extra local-audio --extra webrtc-aec python -m realtime.realtime_voice_local_openai` |
| [realtime_voice_local_openai_live](realtime_voice_local_openai_live.py) | Full-duplex speech-to-speech with OpenAI GPT-Live (hosted reasoning) | `uv run --locked --extra realtime-openai --extra local-audio --extra webrtc-aec python -m realtime.realtime_voice_local_openai_live` |
| [realtime_voice_local_openai_live_backend](realtime_voice_local_openai_live_backend.py) | OpenAI GPT-Live with your own reasoning backend (Claude) | `uv run --locked --extra realtime-openai --extra anthropic --extra local-audio --extra webrtc-aec python -m realtime.realtime_voice_local_openai_live_backend` |
| [realtime_voice_local_personaplex](realtime_voice_local_personaplex.py) | Speech-to-speech with NVIDIA PersonaPlex using local mic/speakers | `uv run --locked --extra local-audio python -m realtime.realtime_voice_local_personaplex` |
| [realtime_voice_local_qwen](realtime_voice_local_qwen.py) | Talk to Qwen Audio Live with a microphone and speakers | `uv run --locked --extra websocket --extra local-audio --extra webrtc-aec python -m realtime.realtime_voice_local_qwen` |
| [realtime_voice_local_rime](realtime_voice_local_rime.py) | Talk to Rime Prism using a local microphone and speakers (English) | `uv run --locked --extra rime --extra local-audio --extra webrtc-aec --extra console python -m realtime.realtime_voice_local_rime` |
| [realtime_voice_local_xai](realtime_voice_local_xai.py) | Speech-to-speech with xAI Grok Realtime using local mic/speakers | `uv run --locked --extra websocket --extra local-audio --extra webrtc-aec python -m realtime.realtime_voice_local_xai` |
| [realtime_voice_openai_image](realtime_voice_openai_image.py) | Show an image to a live OpenAI Realtime session | `uv run --locked --extra realtime-openai python -m realtime.realtime_voice_openai_image` |

## RoomKit Providers

| Source | Scenario | Command |
| --- | --- | --- |
| [`fish_realtime`](providers/fish_realtime.py) | Talk to Fish Audio with a headset and a demo order lookup | `uv run --locked --extra providers --extra local-audio --extra webrtc-aec python -m realtime.providers.fish_realtime` |
| [`meta_realtime`](providers/meta_realtime.py) | Ask Muse about a demo shop using live voice | `uv run --locked --extra providers --extra local-audio --extra webrtc-aec python -m realtime.providers.meta_realtime` |
