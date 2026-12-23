# Desktop

Observe an interface or connect a screen assistant. [All Python examples](../README.md)

Run from `roomkit-examples/python/`. Check the source for credentials, devices,
extra software and arguments before running an example.

| Source | Scenario | Launch command |
| --- | --- | --- |
| [desktop_observations](desktop_observations.py) | Open Alice's contact and verify the resulting heading with a real RoomKit turn | `uv run --locked python -m desktop.desktop_observations` |
| [realtime_desktop_observations](realtime_desktop_observations.py) | A voice call opens Alice's contact while a capture is in flight (RFC §12.4) | `uv run --locked python -m desktop.realtime_desktop_observations` |
| [screen_assistant](screen_assistant/__main__.py) | AI screen assistant with speech-to-speech voice | `uv run --locked --extra screen-capture --extra local-audio --extra gemini --extra sherpa-onnx python -m desktop.screen_assistant` |
| [screen_describe](screen_describe.py) | Screen Description: screen frames analyzed by AI | `uv run --locked --extra screen-capture python -m desktop.screen_describe` |

## RoomKit Tools

See the [desktop guide](https://github.com/roomkit-live/roomkit-tools/blob/main/guide/desktop.md)
for macOS permissions and the [UI guide](https://github.com/roomkit-live/roomkit-tools/blob/main/guide/ui.md)
for Qt and travel demos. The browser example uses a disposable Chrome window.
Its command below shows the options without starting a microphone or a browser.

| Source | Scenario | Command |
| --- | --- | --- |
| [`desktop_context`](inspection/desktop_context.py) | Observe context changes for the macOS apps you choose | `uv run --locked --extra tools python -m desktop.inspection.desktop_context --help` |
| [`network_events`](inspection/network_events.py) | Watch devices join or leave a local network | `uv run --locked --extra tools python -m desktop.inspection.network_events --help` |
| [`roomkit_native_actions`](native/roomkit_native_actions.py) | Copy an order number in a temporary macOS window | `uv run --locked --extra tools python desktop/native/roomkit_native_actions.py --agent --pointer` |
| [`roomkit_native_window`](native/roomkit_native_window.py) | Inspect a demo window on macOS | `uv run --locked --extra tools python desktop/native/roomkit_native_window.py --demo` |
| [`roomkit_travel`](ui/roomkit_travel.py) | Plan a trip in a desktop photo gallery | `uv run --locked --extra tools --extra ui python desktop/ui/roomkit_travel.py --test` |
| [`roomkit_ui`](ui/roomkit_ui.py) | Render an agent-designed Qt interface | `uv run --locked --extra tools --extra ui python desktop/ui/roomkit_ui.py --test` |
| [`roomkit_voice_browser`](native/roomkit_voice_browser.py) | Use a spoken French request to navigate Chrome on macOS | `uv run --locked --extra tools python desktop/native/roomkit_voice_browser.py --help` |

For a live chat in `roomkit_ui` or `roomkit_travel`, add `--extra providers`
before `python`, replace `--test` with `--live`, and configure `OPENAI_BASE_URL`
and `OPENAI_MODEL` for a trusted vLLM endpoint.

For local speech input in `roomkit_travel`, also add `--extra local-audio`
and `--extra sherpa-onnx`. Download the model once with
`uv run --locked python -m roomkit.local_models download zipformer-fr-kroko-2025-08-06`.
The offline UI test uses simulated input and does not load the recognizer.
