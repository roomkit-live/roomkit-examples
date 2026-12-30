# Rust providers

[All Rust examples](../README.md)

## RoomKit Providers

For the following tables, run from `roomkit-examples/rust/providers/` with
Rust 1.94.1 or later. This package has its own lockfile. Inspect each example
before using devices, databases, paid APIs or live input. See the
[setup guide](https://github.com/roomkit-live/roomkit-providers/tree/main/guide).

The [shared library](shared/lib.rs) supplies the local servers and fixtures.
For the media recorder, install FFmpeg development libraries and pkg-config.
The web chat check needs Node.js. Redis and PostgreSQL examples require
disposable test databases. Live voice examples can use your microphone.

### Agents

| Source | Scenario | Command |
| --- | --- | --- |
| [`agent_fallback`](agents/agent_fallback.rs) | Switch providers when an agent request fails | `cargo run --locked --example agent_fallback` |
| [`agent_skills`](agents/agent_skills.rs) | Discover skills and restore an activation after a restart | `cargo run --locked --example agent_skills` |
| [`anthropic_agent`](agents/anthropic_agent.rs) | Connect an agent to an Anthropic-compatible test service | `cargo run --locked --example anthropic_agent` |
| [`openai_agent`](agents/openai_agent.rs) | Use a local OpenAI-compatible service with an agent | `cargo run --locked --example openai_agent` |

### Infrastructure

| Source | Scenario | Command |
| --- | --- | --- |
| [`one_trace`](infrastructure/one_trace.rs) | Export a single OpenTelemetry trace | `cargo run --locked --example one_trace` |
| [`room_on_postgres`](infrastructure/room_on_postgres.rs) | Persist a room on a PostgreSQL test server | `cargo run --locked --features postgres --example room_on_postgres` |
| [`room_on_sqlite`](infrastructure/room_on_sqlite.rs) | Persist a room in SQLite | `cargo run --locked --example room_on_sqlite` |
| [`two_processes`](infrastructure/two_processes.rs) | Coordinate two processes using a Redis test server | `cargo run --locked --features redis --example two_processes` |

### Media

| Source | Scenario | Command |
| --- | --- | --- |
| [`livekit_conference`](media/livekit_conference/main.rs) | Simulate a LiveKit conference | `cargo run --locked --features conference --example livekit_conference` |
| [`room_media_recorder`](media/room_media_recorder.rs) | Check a media recording with FFmpeg | `cargo run --locked --features recorder --example room_media_recorder -- --check` |
| [`webcam`](media/webcam.rs) | Check video processing before opening a camera | `cargo run --locked --features webcam --example webcam -- --check` |

### Models

| Source | Scenario | Command |
| --- | --- | --- |
| [`ai_response_schema`](models/ai_response_schema.rs) | Ask for a response matching a JSON schema | `cargo run --locked --example ai_response_schema` |
| [`behind_a_proxy`](models/behind_a_proxy.rs) | Route a local request through a proxy | `cargo run --locked --example behind_a_proxy` |
| [`decisions`](models/decisions.rs) | Classify an incoming request | `cargo run --locked --example decisions` |
| [`local_messages`](models/local_messages.rs) | Send messages to an Anthropic-compatible local server | `cargo run --locked --example local_messages` |
| [`local_server`](models/local_server.rs) | Send an OpenAI-compatible request to a local test server | `cargo run --locked --example local_server` |
| [`managed_gguf`](models/managed_gguf.rs) | Manage a llama.cpp child process with a test server | `cargo run --locked --example managed_gguf` |
| [`muse_chat`](models/muse_chat.rs) | Send a live chat request to Muse | `cargo run --locked --example muse_chat` |
| [`muse_image`](models/muse_image.rs) | Ask Muse about an image | `cargo run --locked --example muse_image` |
| [`streamed_answer`](models/streamed_answer.rs) | Receive an answer incrementally | `cargo run --locked --example streamed_answer` |

### Servers

| Source | Scenario | Command |
| --- | --- | --- |
| [`server_agent`](servers/server_agent.rs) | Run an agent behind a WebSocket server | `cargo run --locked --example server_agent` |
| [`web_chat`](servers/web_chat.rs) | Connect a browser client to an agent | `cargo run --locked --example web_chat` |

### Tools

| Source | Scenario | Command |
| --- | --- | --- |
| [`agent_tool_history`](tools/agent_tool_history.rs) | Keep tool history across model requests | `cargo run --locked --example agent_tool_history` |
| [`agent_tool_search`](tools/agent_tool_search.rs) | Discover tools on demand | `cargo run --locked --example agent_tool_search` |
| [`agent_tools`](tools/agent_tools.rs) | Execute tools from a model response | `cargo run --locked --example agent_tools` |
| [`close_from_a_tool`](tools/close_from_a_tool.rs) | End a conversation from a tool handler | `cargo run --locked --example close_from_a_tool` |
| [`mcp_tools`](tools/mcp_tools.rs) | Connect an agent to a local MCP server | `cargo run --locked --example mcp_tools` |
| [`tool_call_intent`](tools/tool_call_intent.rs) | Observe a tool request before dispatch | `cargo run --locked --example tool_call_intent` |

### Voice

| Source | Scenario | Command |
| --- | --- | --- |
| [`gpt_live`](voice/gpt_live.rs) | Check a GPT-Live conversation with a mock peer | `cargo run --locked --example gpt_live` |
| [`gradium_dialogue`](voice/gradium_dialogue.rs) | Synthesize a dialogue with Gradium | `cargo run --locked --example gradium_dialogue` |
| [`realtime_voice_local_fish_audio`](voice/gpt_live/realtime_voice_local_fish_audio.rs) | Start a live Fish Audio conversation with a headset | `cargo run --locked --features local-audio --example realtime_voice_local_fish_audio` |
| [`realtime_voice_local_openai_live`](voice/gpt_live/realtime_voice_local_openai_live.rs) | Use a headset for a GPT-Live conversation | `cargo run --locked --features local-audio --example realtime_voice_local_openai_live` |
| [`realtime_voice_openai_image`](voice/gpt_live/realtime_voice_openai_image.rs) | Share an image with a realtime model | `cargo run --locked --features local-audio --example realtime_voice_openai_image` |
| [`stt_deepgram_mic`](voice/stt_deepgram_mic/main.rs) | Transcribe microphone audio with Deepgram | `cargo run --locked --features microphone --example stt_deepgram_mic` |
| [`tts_elevenlabs_speaker`](voice/tts_elevenlabs_speaker/main.rs) | Check speech synthesis with a fixture before using a speaker | `cargo run --locked --example tts_elevenlabs_speaker -- --check` |
| [`voice_channel`](voice/voice_channel/main.rs) | Assemble a local voice pipeline | `cargo run --locked --features local-audio --example voice_channel` |
| [`voice_local_agent`](voice/voice_local_agent/main.rs) | Speak with a local voice agent | `cargo run --locked --features local-audio --example voice_local_agent` |
| [`wake_word`](voice/wake_word/main.rs) | Start a conversation with a wake word | `cargo run --locked --features local-audio,sherpa-onnx --example wake_word` |
| [`wake_word_tinyasr`](voice/wake_word/tinyasr.rs) | Start a conversation with a wake word heard by TinyASR, which allows commercial use | `cargo run --locked --features local-audio,tinyasr --example wake_word_tinyasr` |
