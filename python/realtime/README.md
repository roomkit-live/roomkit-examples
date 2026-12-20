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
| [`audio_telemetry`](providers/audio_telemetry.py) | Send two simulated tracks or a Gemini Live call to [Monitor](#monitor-both-sides-of-a-call) | `uv run --locked --extra providers python -m realtime.providers.audio_telemetry` |
| [`fish_realtime`](providers/fish_realtime.py) | Talk to Fish Audio with a headset and a demo order lookup | `uv run --locked --extra providers --extra local-audio --extra webrtc-aec python -m realtime.providers.fish_realtime` |
| [`meta_realtime`](providers/meta_realtime.py) | Ask Muse about a demo shop using live voice | `uv run --locked --extra providers --extra local-audio --extra webrtc-aec python -m realtime.providers.meta_realtime` |
| [`nova_sonic`](providers/nova_sonic.py) | [Talk to Amazon Nova 2.5 Sonic](#amazon-nova-sonic) and look up a box colour by voice | `uv run --locked --extra providers --extra local-audio python -m realtime.providers.nova_sonic --profile roomkit` |

### Amazon Nova Sonic

Use a headset and allow microphone access. This two-minute demo sends audio
to Amazon Bedrock and incurs charges. Press Ctrl+C to end the call early.
Nova 2.5 Sonic uses a [signed bidirectional stream](https://docs.aws.amazon.com/bedrock/latest/userguide/api-keys-reference.html).
Your AWS identity needs `bedrock:InvokeModel` for `amazon.nova-2-5-sonic`.

Use [AWS CLI v2](https://docs.aws.amazon.com/cli/latest/userguide/cli-configure-sign-in.html)
to sign in to the project's region (Ohio in this example). The [voice session](https://docs.aws.amazon.com/bedrock/latest/userguide/model-card-amazon-nova-2-5-sonic.html)
opens in Northern Virginia (`us-east-1`) by default. Use `--region` to select another
supported Sonic region.

```sh
aws login --profile roomkit --region us-east-2
uv run --locked --extra providers --extra local-audio python -m realtime.providers.nova_sonic --profile roomkit
aws logout --profile roomkit
```

If you already have `AWS_ACCESS_KEY_ID` and `AWS_SECRET_ACCESS_KEY` in your
environment, omit `--profile`. Include `AWS_SESSION_TOKEN` for temporary credentials.

Ask “De quelle couleur est la boîte numéro sept ?” The local tool returns
“turquoise” and Sonic speaks the answer. Both sides appear in the terminal.
Try interrupting the reply. Add `--voice florian` to change the default voice, `ambre`.

### Monitor both sides of a call

Start a receiver that accepts streaming HTTP POSTs with mono `audio/L16`.
For [Audio Telemetry Studio](https://github.com/karmishhh/audio-telemetry-engine/pull/1),
use the version with **Monitor** and open that tab at <http://127.0.0.1:8000>
before starting the sender. Leave it open while the example runs.

**Quick receiver check** — From `roomkit-examples/python/`, send two test tracks
using only Python 3.12+ and curl. This path skips the SDK and the native build.

```sh
python3 realtime/providers/audio_telemetry.py --preview
```

**RoomKit publisher** — Send the same signals through `AudioTelemetry` with
the following command. The first run builds the [pinned Rust bindings](https://github.com/roomkit-live/roomkit-providers/blob/c3e39bf78dcf56e2a79d95244814e557388297db/CONTRIBUTING.md#development-environment)
and needs their native build tools, including Rust 1.98+ on Apple Silicon.

```sh
uv run --locked --extra providers python -m realtime.providers.audio_telemetry
```

Find the printed `roomkit-…` source. **Caller** and **Agent** overlap once,
then take turns with a pause. The program uses the local `say` command on
macOS and otherwise generates two tones. Tones show up on the level meters
and spectrograms but may not trigger speech detection. This mode uses no
microphone, speakers or API key. Click **Freeze view** before it ends to inspect it.

**Gemini Live** — Set `GEMINI_API_KEY` in your environment, put on headphones
and allow microphone access. The model and voice default to `gemini-3.8-live`
and `Aoede`. Override them with `GEMINI_MODEL` and `GEMINI_VOICE`.

```sh
uv run --locked --extra providers --extra local-audio --extra webrtc-aec --extra realtime-gemini \
  python -m realtime.providers.audio_telemetry --gemini
```

Gemini Live receives your voice and may incur charges. The local audio backend
pairs each microphone frame with its echo cancellation reference, including
silence. Monitor receives **Caller** and **Gemini** as separate 24 kHz tracks.
Press Ctrl+C to stop both streams. Only share authorized audio with a trusted
receiver. All three commands accept `--endpoint URL` to override the full upload URL,
which defaults to `http://127.0.0.1:8000/v1/ingest`. Studio does not record audio
on that route.
