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
