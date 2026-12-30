# Voice

Transcribe, synthesize and process audio. [All Python examples](../README.md)

Run from `roomkit-examples/python/`. Check the source for credentials, devices,
extra software and arguments before running an example.

## Assistants

| Source | Scenario | Launch command |
| --- | --- | --- |
| [buzz_voice_agent](assistants/buzz_voice_agent.py) | Voice AI in a Buzz huddle (speech-to-speech with Gemini Live) | `uv run --locked --extra buzz --extra realtime-gemini python -m voice.assistants.buzz_voice_agent` |
| [radio_orbite](assistants/radio_orbite.py) | Radio Orbite, a two-host show with a French script or a live local writer | `uv run --locked --extra gradium python -m voice.assistants.radio_orbite` |
| [resume_after_cut](assistants/resume_after_cut.py) | An agent that knows it was cut off, and goes on when the person lets it | `uv run --locked python -m voice.assistants.resume_after_cut` |
| [voice_azure_mai_agent](assistants/voice_azure_mai_agent.py) | A voice agent on Microsoft's MAI models: talk to it through your microphone | `uv run --locked --extra azure-speech --extra providers --extra local-audio python -m voice.assistants.voice_azure_mai_agent` |
| [voice_cloud](assistants/voice_cloud.py) | Cloud voice assistant with local microphone | `uv run --locked --extra local-audio --extra providers --extra deepgram --extra elevenlabs --extra sherpa-onnx --extra webrtc-aec python -m voice.assistants.voice_cloud` |
| [voice_deepgram_grok](assistants/voice_deepgram_grok.py) | Voice assistant with Deepgram STT + Claude Haiku + Grok TTS | `uv run --locked --extra local-audio --extra providers --extra deepgram --extra webrtc-aec python -m voice.assistants.voice_deepgram_grok` |
| [voice_delivery_idempotency](assistants/voice_delivery_idempotency.py) | Deduplicate proactive voice delivery, including retries and a SQLite restart | `uv run --locked --extra providers python -m voice.assistants.voice_delivery_idempotency` |
| [voice_fastrtc](assistants/voice_fastrtc.py) | Voice assistant over FastRTC (WebSocket transport) | `uv run --locked --extra fastrtc --extra providers --extra deepgram --extra elevenlabs uvicorn voice.assistants.voice_fastrtc:app` |
| [voice_fluxions](assistants/voice_fluxions.py) | Vui hosted by fluxions.ai: the voices, a streamed reply, a whole render | `uv run --locked --extra fluxions python -m voice.assistants.voice_fluxions` |
| [voice_gemini](assistants/voice_gemini.py) | A voice assistant that is Gemini end to end, and acts its lines | `uv run --locked --extra gemini --extra local-audio python -m voice.assistants.voice_gemini` |
| [voice_gradium](assistants/voice_gradium.py) | Cloud voice assistant with Gradium STT + TTS | `uv run --locked --extra local-audio --extra providers --extra gradium --extra webrtc-aec python -m voice.assistants.voice_gradium` |
| [voice_greeting](assistants/voice_greeting.py) | Voice greeting patterns | `uv run --locked python -m voice.assistants.voice_greeting` |
| [voice_local_offline](assistants/voice_local_offline.py) | A voice agent that runs with no network: every model on this machine | `uv run --locked --extra sherpa-onnx --extra smart-turn --extra llamacpp --extra rnnoise --extra local-audio python -m voice.assistants.voice_local_offline` |
| [voice_local_onnx_vllm](assistants/voice_local_onnx_vllm.py) | Fully local voice assistant with sherpa-onnx + local LLM | `uv run --locked --extra local-audio --extra vllm --extra sherpa-onnx python -m voice.assistants.voice_local_onnx_vllm` |
| [voice_local_pocket_fr](assistants/voice_local_pocket_fr.py) | French Pocket TTS on CPU with optional gain control (`AGC=webrtc`) | `uv run --locked --extra local-audio --extra webrtc-aec --extra llamacpp --extra sherpa-onnx --extra pocket-tts --extra smart-turn python -m voice.assistants.voice_local_pocket_fr` |
| [voice_local_vui](assistants/voice_local_vui.py) | Local voice assistant with Vui Nano: it hears the conversation | `uv run --locked --python 3.12 --extra local-audio --extra webrtc-aec --extra llamacpp --extra sherpa-onnx --extra smart-turn --extra vui python -m voice.assistants.voice_local_vui` |
| [voice_scenario_backend](assistants/voice_scenario_backend.py) | The voice test bench: a simulated phone and a hook timeline | `uv run --locked python -m voice.assistants.voice_scenario_backend` |
| [voice_sensitive_data](assistants/voice_sensitive_data.py) | DTMF redaction and recording encryption (RFC Section 17.6) | `uv run --locked python -m voice.assistants.voice_sensitive_data` |
| [voice_session_ending](assistants/voice_session_ending.py) | A call that ends by itself: after a silence, or when the model hangs up | `uv run --locked python -m voice.assistants.voice_session_ending` |
| [voice_vui_context](assistants/voice_vui_context.py) | Vui Nano answers inside the conversation, user audio and barge-in included | `uv run --locked --extra vui python -m voice.assistants.voice_vui_context` |
| [voice_webtransport](assistants/voice_webtransport.py) | WebTransport voice echo — low-latency audio via QUIC datagrams | `uv run --locked --extra webtransport python -m voice.assistants.voice_webtransport` |

## Audio

| Source | Scenario | Launch command |
| --- | --- | --- |
| [aicoustics_denoiser](audio/aicoustics_denoiser.py) | Quick test: record mic audio and show ai&#124;coustics Quail denoising stats | `uv run --locked --extra aicoustics --extra local-audio python -m voice.audio.aicoustics_denoiser` |
| [audio_level_vu_meter](audio/audio_level_vu_meter.py) | Audio level VU meter with local mic/speakers | `uv run --locked --extra local-audio python -m voice.audio.audio_level_vu_meter` |
| [dpdfnet_denoiser](audio/dpdfnet_denoiser.py) | DPDFNet noise suppression on the inbound audio pipeline | `uv run --locked --extra sherpa-onnx python -m voice.audio.dpdfnet_denoiser` |
| [shared_mic_capture](audio/shared_mic_capture.py) | Capture that outlives a session: never lose the start of a phrase | `uv run --locked --extra realtime-gemini --extra local-audio python -m voice.audio.shared_mic_capture` |
| [test_rnnoise_live](audio/test_rnnoise_live.py) | Quick test: record mic audio and show RNNoise noise reduction stats | `uv run --locked --extra local-audio --extra rnnoise python -m voice.audio.test_rnnoise_live` |
| [voice_local_phonon](audio/voice_local_phonon.py) | French Phonon TTS on CPU with optional gain control (`AGC=webrtc`) | `uv run --locked --extra local-audio --extra webrtc-aec --extra llamacpp --extra sherpa-onnx --extra phonon python -m voice.audio.voice_local_phonon` |
| [voice_pipeline](audio/voice_pipeline.py) | Voice channel with audio processing pipeline | `uv run --locked python -m voice.audio.voice_pipeline` |
| [voice_pipeline_advanced](audio/voice_pipeline_advanced.py) | Advanced audio pipeline features | `uv run --locked python -m voice.audio.voice_pipeline_advanced` |
| [voice_pipeline_speakers](audio/voice_pipeline_speakers.py) | RoomKit - a voice room that names who speaks from the pipeline's diarization | `uv run --locked --extra meta-stt --extra local-audio --extra sherpa-onnx python -m voice.audio.voice_pipeline_speakers` |
| [voice_sherpa_onnx_vad](audio/voice_sherpa_onnx_vad.py) | Neural VAD + Denoiser with sherpa-onnx | `uv run --locked --extra local-audio --extra sherpa-onnx python -m voice.audio.voice_sherpa_onnx_vad` |
| [voice_smart_turn](audio/voice_smart_turn.py) | Audio-native turn detection with smart-turn | `uv run --locked --extra local-audio --extra vllm --extra sherpa-onnx --extra smart-turn python -m voice.audio.voice_smart_turn` |
| [wake_word](audio/wake_word.py) | A wake phrase you type, recognized on this machine, opens a call | `uv run --locked --extra realtime-gemini --extra local-audio --extra sherpa-onnx python -m voice.audio.wake_word` |
| [wake_word_tinyasr](audio/wake_word_tinyasr.py) | A wake phrase heard by TinyASR, which allows commercial use, opens a call | `uv run --locked --extra realtime-gemini --extra local-audio --extra tinyasr python -m voice.audio.wake_word_tinyasr` |
| [wav_recorder](audio/wav_recorder.py) | Debug audio recording with WavFileRecorder | `uv run --locked python -m voice.audio.wav_recorder` |

## Speech to text

| Source | Scenario | Launch command |
| --- | --- | --- |
| [stt_deepgram_diarization](stt/stt_deepgram_diarization.py) | RoomKit - who said what in a recording, with Deepgram's diarizer | `uv run --locked --extra deepgram --extra local-audio python -m voice.stt.stt_deepgram_diarization` |
| [stt_gemini_transcribe_live](stt/stt_gemini_transcribe_live.py) | RoomKit - live speech-to-text on Gemini 3.5 Transcribe | `uv run --locked --extra gemini python -m voice.stt.stt_gemini_transcribe_live` |
| [stt_gemini_transcribe_mic](stt/stt_gemini_transcribe_mic.py) | RoomKit - speak into your microphone and watch the text appear | `uv run --locked --extra providers --extra local-audio python -m voice.stt.stt_gemini_transcribe_mic` |
| [stt_meta_live](stt/stt_meta_live.py) | RoomKit - live speech-to-text on Meta Muse Voice Transcribe | `uv run --locked --extra meta-stt python -m voice.stt.stt_meta_live` |
| [stt_meta_mic](stt/stt_meta_mic.py) | RoomKit - speak into your microphone and watch Meta Muse transcribe it | `uv run --locked --extra meta-stt --extra local-audio python -m voice.stt.stt_meta_mic` |
| [voice_azure_mai](stt/voice_azure_mai.py) | Microsoft MAI voices both ways: MAI-Voice speaks a sentence, MAI-Transcribe hears it | `uv run --locked --extra azure-speech python -m voice.stt.voice_azure_mai` |
| [voice_deepgram_language_lock](stt/voice_deepgram_language_lock.py) | Deepgram STT that detects the language, then locks on it | `uv run --locked --extra local-audio --extra providers --extra deepgram --extra elevenlabs python -m voice.stt.voice_deepgram_language_lock` |
| [voice_meta_diarization](stt/voice_meta_diarization.py) | RoomKit - a voice room that knows who is speaking (Meta Muse diarization) | `uv run --locked --extra meta-stt --extra local-audio python -m voice.stt.voice_meta_diarization` |
| [voice_parakeet_tdt](stt/voice_parakeet_tdt.py) | Local voice assistant with NVIDIA Parakeet TDT STT | `uv run --locked --extra local-audio --extra vllm --extra sherpa-onnx python -m voice.stt.voice_parakeet_tdt` |
| [voice_qwen3_asr](stt/voice_qwen3_asr.py) | Voice assistant with Qwen3-ASR speech recognition | `uv run --locked --extra local-audio --extra vllm --extra sherpa-onnx python -m voice.stt.voice_qwen3_asr` |
| [voice_voxtral](stt/voice_voxtral.py) | A voice agent on Mistral end to end: talk to it through your microphone | `uv run --locked --extra mistral-voice --extra mistral --extra local-audio python -m voice.stt.voice_voxtral` |
| [voice_voxtral_diarization](stt/voice_voxtral_diarization.py) | RoomKit - a voice room that knows who is speaking (Mistral Voxtral diarization) | `uv run --locked --extra mistral-voice --extra local-audio python -m voice.stt.voice_voxtral_diarization` |

## Text to speech

| Source | Scenario | Launch command |
| --- | --- | --- |
| [gemini_tts](tts/gemini_tts.py) | Google Gemini text-to-speech example | `uv run --locked --extra gemini python -m voice.tts.gemini_tts` |
| [gemini_tts_room](tts/gemini_tts_room.py) | A room that speaks whatever is written in it | `uv run --locked --extra gemini --extra local-audio python -m voice.tts.gemini_tts_room` |
| [gemini_tts_voices](tts/gemini_tts_voices.py) | Find voices in Gemini's catalog and voice a dialogue with two of them | `uv run --locked --extra gemini python -m voice.tts.gemini_tts_voices` |
| [gemini_voice_design](tts/gemini_voice_design.py) | Make a Gemini voice from a description, or from your own recording | `uv run --locked --extra gemini python -m voice.tts.gemini_voice_design` |
| [grok_tts](tts/grok_tts.py) | Grok (xAI) text-to-speech example | `uv run --locked --extra providers python -m voice.tts.grok_tts` |
| [kokoro_tts_room](tts/kokoro_tts_room.py) | A room that speaks whatever is written in it, with Kokoro | `uv run --locked --extra sherpa-onnx --extra local-audio python -m voice.tts.kokoro_tts_room` |
| [list_voices](tts/list_voices.py) | Discover the voices each realtime (speech-to-speech) provider supports | `uv run --locked --extra providers python -m voice.tts.list_voices` |
| [voice_elevenlabs_context](tts/voice_elevenlabs_context.py) | ElevenLabs continues its voice from one response to the next (RFC §12.2.2) | `uv run --locked --extra elevenlabs python -m voice.tts.voice_elevenlabs_context` |
| [voice_expressive](tts/voice_expressive.py) | ElevenLabs expressive voice assistant | `uv run --locked --extra elevenlabs --extra local-audio --extra providers --extra deepgram python -m voice.tts.voice_expressive` |
| [voice_fish_audio](tts/voice_fish_audio.py) | Fish Audio Drama 3: a plain line, a directed one, a fed stream and a dialogue | `uv run --locked --extra fish-audio python -m voice.tts.voice_fish_audio` |
| [voice_neutts](tts/voice_neutts.py) | Local French assistant with NeuTTS Mini 1 | `uv run --locked --extra local-audio --extra vllm --extra sherpa-onnx --extra neutts python -m voice.tts.voice_neutts` |
| [voice_qwen3_tts](tts/voice_qwen3_tts.py) | Voice assistant with Qwen3-TTS zero-shot voice cloning | `uv run --locked --extra local-audio --extra openai --extra sherpa-onnx --extra qwen-tts python -m voice.tts.voice_qwen3_tts` |
| [voice_rime](tts/voice_rime.py) | Synthesize speech with Rime Coda or Mist v3, then transcribe it with Rime STT | `uv run --locked --extra rime python -m voice.tts.voice_rime` |
| [voice_say_play](tts/voice_say_play.py) | Proactive voice: say() and play() | `uv run --locked python -m voice.tts.voice_say_play` |
| [voice_sentence_budget](tts/voice_sentence_budget.py) | A voice agent that says at most four sentences per reply | `uv run --locked python -m voice.tts.voice_sentence_budget` |
| [voice_strip_technical_text](tts/voice_strip_technical_text.py) | Never read technical text aloud: a tool call, a note to self, a separator | `uv run --locked python -m voice.tts.voice_strip_technical_text` |
| [voice_tts_context](tts/voice_tts_context.py) | A TTS provider that hears the conversation so far (RFC §12.2.2) | `uv run --locked python -m voice.tts.voice_tts_context` |

## RoomKit Providers

| Source | Scenario | Command |
| --- | --- | --- |
| [`mlx_audio_stt`](providers/mlx_audio_stt.py) | Transcribe a WAV recording on Apple silicon | `uv run --locked --extra providers python -m voice.providers.mlx_audio_stt --help` |
| [`zonos_tts`](providers/zonos_tts.py) | List ZONOS3 Mini speakers and synthesize a WAV | `uv run --locked --extra providers python -m voice.providers.zonos_tts --list` |

### ZONOS3 Mini

Start the [ZONOS3 Mini server](https://github.com/Zyphra/ZONOS3-Mini) and open
[Voice Studio](http://127.0.0.1:1919/studio). Run from `roomkit-examples/python/`.
The first run installs the [published provider package](../README.md#tools-and-providers).

```sh
uv run --locked --extra providers python -m voice.providers.zonos_tts --voice Gaspard --text "Bonjour, je suis votre assistant virtuel."
uv run --locked --extra providers python -m voice.providers.zonos_tts --voice Imogen --language en-GB --text "Hello from RoomKit." --output imogen.wav
```

Select an ID or unique name prefix from `--list`. Each run writes or replaces
`zonos.wav` unless you supply `--output`. Add `--play` to listen with `afplay`
or `aplay`. The example sends text to the selected server and needs no microphone.

The default `--mode embedding` works with the supplied voices and uploaded
embeddings. To compare a preset with its original recording as the reference,
try `--mode reference` with the same `--seed` (default 42). The example leaves
speaking rate and silence prefill at the server defaults. Forcing a high rate
can cut off the last syllable of a sentence.

For a faster delivery, try `--speed 1.2`. This speeds up the finished WAV
by 20% while keeping the pitch and sample rate. Playback uses the same file.
The default `--speed 1` saves the original audio. Other speeds use FFmpeg on
your PATH or the optional `imageio-ffmpeg` package.

```sh
uv run --locked --extra providers --with imageio-ffmpeg python -m voice.providers.zonos_tts --voice Gaspard --mode reference --speed 1.2 --text "Bonjour, je suis votre assistant virtuel." --play
```

To include speakers cached by your own Studio session, set
`ZONOS3_SESSION_ID` in your local environment to the `zvs.session` value
from Studio's browser storage. Treat this value as private. The presets
require no session ID.
